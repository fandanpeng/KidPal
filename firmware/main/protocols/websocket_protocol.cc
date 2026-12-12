#include "websocket_protocol.h"
#include "board.h"
#include "system_info.h"
#include "application.h"
#include "settings.h"
#include "certs/ws_tls_ca.h"

#include <cstring>
#include <new>
#include <cJSON.h>
#include <esp_log.h>
#include <esp_heap_caps.h>
#include <arpa/inet.h>
#include "assets/lang_config.h"

#define TAG "WS"

WebsocketProtocol::WebsocketProtocol() {
    event_group_handle_ = xEventGroupCreate();
}

WebsocketProtocol::~WebsocketProtocol() {
    vEventGroupDelete(event_group_handle_);
}

bool WebsocketProtocol::Start() {
    // Only connect to server when audio channel is needed
    return true;
}

bool WebsocketProtocol::SendAudio(std::unique_ptr<AudioStreamPacket> packet) {
    if (websocket_ == nullptr || !websocket_->IsConnected()) {
        return false;
    }

    if (kProtocolVersion == 2) {
        std::string serialized;
        serialized.resize(sizeof(BinaryProtocol2) + packet->payload.size());
        auto bp2 = (BinaryProtocol2*)serialized.data();
        bp2->version = htons(kProtocolVersion);
        bp2->type = 0;
        bp2->reserved = 0;
        bp2->timestamp = htonl(packet->timestamp);
        bp2->payload_size = htonl(packet->payload.size());
        memcpy(bp2->payload, packet->payload.data(), packet->payload.size());

        return websocket_->Send(serialized.data(), serialized.size(), true);
    } else if (kProtocolVersion == 3) {
        std::string serialized;
        serialized.resize(sizeof(BinaryProtocol3) + packet->payload.size());
        auto bp3 = (BinaryProtocol3*)serialized.data();
        bp3->type = 0;
        bp3->reserved = 0;
        bp3->payload_size = htons(packet->payload.size());
        memcpy(bp3->payload, packet->payload.data(), packet->payload.size());

        return websocket_->Send(serialized.data(), serialized.size(), true);
    } else {
        return websocket_->Send(packet->payload.data(), packet->payload.size(), true);
    }
}

bool WebsocketProtocol::SendText(const std::string& text) {
    if (websocket_ == nullptr || !websocket_->IsConnected()) {
        return false;
    }

    if (!websocket_->Send(text)) {
        ESP_LOGE(TAG, "Failed to send text: %s", text.c_str());
        SetError(Lang::Strings::SERVER_ERROR);
        return false;
    }

    return true;
}

bool WebsocketProtocol::IsAudioChannelOpened() const {
    return websocket_ != nullptr && websocket_->IsConnected() && !error_occurred_ && !IsTimeout();
}

void WebsocketProtocol::CloseAudioChannel() {
    /* [S7] 本地主动关分类标记: 置位先于 reset——reset 析构若回调 OnDisconnected
     * （plan 实现前核项）, 标记已覆盖析构路径（本地关不被误判服务端/网络侧断）。 */
    local_close_pending_ = true;
    websocket_.reset();
}

bool WebsocketProtocol::OpenAudioChannel() {
    /* 261014-r2 A2 次因修正: 旧通道（IsAudioChannelOpened()==false 但 TCP 未断、超时
     * 120s）若在下方新建套接字处裸重赋值析构, 其断连回调会因本地关标记已被复位而误判
     * 服务端/网络侧断 -> Schedule(SetDeviceState(Idle)) 积压到主循环解阻后压在新会话之后,
     * 产生 listening->idle 毛刺。故函数顶部先按本地关分类拆除旧通道, 其 reset() 同步等
     * receive task 退出, stale 回调当场抑制。真服务端/网络侧断分支（本地关分类未置位的
     * 路径）零改动。 */
    if (websocket_) {
        CloseAudioChannel();
    }
    /* [S7] 新连接分类基线复位: 上一连接的陈旧「本地关」标记不污染新连接分类。 */
    local_close_pending_ = false;
    Settings settings("websocket", false);
    std::string url = settings.GetString("url");
    std::string token = settings.GetString("token");
    /* 协议版本钉为常量 1（261212-ws-protocol-version-pin / ARQ-260906）：下方仍读存储
     * 里的 version 键仅作告警判据——历史事故是配网脚本把 2 写进存储、设备按版本 2 去
     * 拆云端发来的裸 Opus 帧而无声。现无论存储值为何都用 kProtocolVersion 建连；存储值
     * 非 0 也非 1 时忽略并告警。 */
    int stored_version = settings.GetInt("version");
    if (stored_version != 0 && stored_version != kProtocolVersion) {
        ESP_LOGW(TAG, "ignoring stored websocket protocol version %d; pinned to %d",
                 stored_version, kProtocolVersion);
    }

    error_occurred_ = false;

    auto network = Board::GetInstance().GetNetwork();
    websocket_ = network->CreateWebSocket(1);
    if (websocket_ == nullptr) {
        ESP_LOGE(TAG, "Failed to create websocket");
        return false;
    }

    if (!token.empty()) {
        // If token not has a space, add "Bearer " prefix
        if (token.find(" ") == std::string::npos) {
            token = "Bearer " + token;
        }
        websocket_->SetHeader("Authorization", token.c_str());
    }
    websocket_->SetHeader("Protocol-Version", std::to_string(kProtocolVersion).c_str());
    websocket_->SetHeader("Device-Id", SystemInfo::GetMacAddress().c_str());
    websocket_->SetHeader("Client-Id", Board::GetInstance().GetUuid().c_str());

    websocket_->OnData([this](const char* data, size_t len, bool binary) {
        if (binary) {
            if (on_incoming_audio_ != nullptr) {
                if (kProtocolVersion == 2) {
                    if (len < sizeof(BinaryProtocol2)) {
                        ESP_LOGE(TAG, "WS v2 frame too short: len=%u < %u", (unsigned)len, (unsigned)sizeof(BinaryProtocol2));
                        return;
                    }
                    BinaryProtocol2* bp2 = (BinaryProtocol2*)data;
                    bp2->version = ntohs(bp2->version);
                    bp2->type = ntohs(bp2->type);
                    bp2->timestamp = ntohl(bp2->timestamp);
                    bp2->payload_size = ntohl(bp2->payload_size);
                    auto payload = (uint8_t*)bp2->payload;
                    if (bp2->payload_size > len - sizeof(BinaryProtocol2)) {
                        ESP_LOGE(TAG, "WS v2 frame payload_size invalid: %u > %u (len=%u)", bp2->payload_size, (unsigned)(len - sizeof(BinaryProtocol2)), (unsigned)len);
                        return;
                    }
                    try {
                        on_incoming_audio_(std::make_unique<AudioStreamPacket>(AudioStreamPacket{
                            .sample_rate = server_sample_rate_,
                            .frame_duration = server_frame_duration_,
                            .timestamp = bp2->timestamp,
                            .payload = std::vector<uint8_t>(payload, payload + bp2->payload_size)
                        }));
                    } catch (const std::bad_alloc&) {
                        ESP_LOGE(TAG, "WS v2 OOM: payload_size=%u free_heap=%u", bp2->payload_size, (unsigned)esp_get_free_heap_size());
                        return;
                    }
                } else if (kProtocolVersion == 3) {
                    if (len < sizeof(BinaryProtocol3)) {
                        ESP_LOGE(TAG, "WS v3 frame too short: len=%u < %u", (unsigned)len, (unsigned)sizeof(BinaryProtocol3));
                        return;
                    }
                    BinaryProtocol3* bp3 = (BinaryProtocol3*)data;
                    bp3->type = bp3->type;
                    bp3->payload_size = ntohs(bp3->payload_size);
                    auto payload = (uint8_t*)bp3->payload;
                    if (bp3->payload_size > len - sizeof(BinaryProtocol3)) {
                        ESP_LOGE(TAG, "WS v3 frame payload_size invalid: %u > %u (len=%u)", bp3->payload_size, (unsigned)(len - sizeof(BinaryProtocol3)), (unsigned)len);
                        return;
                    }
                    try {
                        on_incoming_audio_(std::make_unique<AudioStreamPacket>(AudioStreamPacket{
                            .sample_rate = server_sample_rate_,
                            .frame_duration = server_frame_duration_,
                            .timestamp = 0,
                            .payload = std::vector<uint8_t>(payload, payload + bp3->payload_size)
                        }));
                    } catch (const std::bad_alloc&) {
                        ESP_LOGE(TAG, "WS v3 OOM: payload_size=%u free_heap=%u", bp3->payload_size, (unsigned)esp_get_free_heap_size());
                        return;
                    }
                } else {
                    try {
                        on_incoming_audio_(std::make_unique<AudioStreamPacket>(AudioStreamPacket{
                            .sample_rate = server_sample_rate_,
                            .frame_duration = server_frame_duration_,
                            .timestamp = 0,
                            .payload = std::vector<uint8_t>((uint8_t*)data, (uint8_t*)data + len)
                        }));
                    } catch (const std::bad_alloc&) {
                        ESP_LOGE(TAG, "WS raw OOM: len=%u free_heap=%u", (unsigned)len, (unsigned)esp_get_free_heap_size());
                        return;
                    }
                }
            }
        } else {
            // Parse JSON data
            auto root = cJSON_Parse(data);
            auto type = cJSON_GetObjectItem(root, "type");
            if (cJSON_IsString(type)) {
                if (strcmp(type->valuestring, "hello") == 0) {
                    ParseServerHello(root);
                } else {
                    if (on_incoming_json_ != nullptr) {
                        on_incoming_json_(root);
                    }
                }
            } else {
                ESP_LOGE(TAG, "Missing message type, data: %s", data);
            }
            cJSON_Delete(root);
        }
        last_incoming_time_ = std::chrono::steady_clock::now();
    });

    websocket_->OnDisconnected([this]() {
        ESP_LOGI(TAG, "Websocket disconnected");
        /* [S7] 先消费标记再走回调分支: 本地主动关（Application CloseAudioChannel 置位）
         * 消费后不触发关闭回调（A 路径零触发——本地关非服务端/网络侧断, 不自动重连）;
         * 服务端/网络侧断走回调分支。消费位次先于回调（分类互斥的协议层半）。 */
        if (local_close_pending_) {
            local_close_pending_ = false;
            return;
        }
        if (on_audio_channel_closed_ != nullptr) {
            on_audio_channel_closed_();
        }
    });

    ESP_LOGI(TAG, "Connecting to websocket server: %s with version: %d", url.c_str(), kProtocolVersion);
    // 自签 CA pinning (V10): 开启证书校验 —— cacert 已经 mbedtls custom cert bundle
    // 收进 esp_crt_bundle_attach 信任面 (certs/kidpal_ca.pem)。wss 握手按嵌入 CA 校验。
    ws_tls_ca::VerifyCacertConfigured();
    if (!websocket_->Connect(url.c_str())) {
        ESP_LOGE(TAG, "Failed to connect to websocket server, code=%d", websocket_->GetLastError());
        SetError(Lang::Strings::SERVER_NOT_CONNECTED);
        return false;
    }

    // Send hello message to describe the client
    auto message = GetHelloMessage();
    if (!SendText(message)) {
        return false;
    }

    // Wait for server hello
    EventBits_t bits = xEventGroupWaitBits(event_group_handle_, WEBSOCKET_PROTOCOL_SERVER_HELLO_EVENT, pdTRUE, pdFALSE, pdMS_TO_TICKS(10000));
    if (!(bits & WEBSOCKET_PROTOCOL_SERVER_HELLO_EVENT)) {
        ESP_LOGE(TAG, "Failed to receive server hello");
        SetError(Lang::Strings::SERVER_TIMEOUT);
        return false;
    }

    if (on_audio_channel_opened_ != nullptr) {
        on_audio_channel_opened_();
    }

    return true;
}

std::string WebsocketProtocol::GetHelloMessage() {
    // keys: message type, version, audio_params (format, sample_rate, channels)
    cJSON* root = cJSON_CreateObject();
    cJSON_AddStringToObject(root, "type", "hello");
    cJSON_AddNumberToObject(root, "version", kProtocolVersion);
    cJSON* features = cJSON_CreateObject();
#if CONFIG_USE_SERVER_AEC
    cJSON_AddBoolToObject(features, "aec", true);
#endif
    cJSON_AddBoolToObject(features, "mcp", true);
    cJSON_AddItemToObject(root, "features", features);
    cJSON_AddStringToObject(root, "transport", "websocket");
    cJSON* audio_params = cJSON_CreateObject();
    cJSON_AddStringToObject(audio_params, "format", "opus");
    cJSON_AddNumberToObject(audio_params, "sample_rate", 16000);
    cJSON_AddNumberToObject(audio_params, "channels", 1);
    cJSON_AddNumberToObject(audio_params, "frame_duration", OPUS_FRAME_DURATION_MS);
    cJSON_AddItemToObject(root, "audio_params", audio_params);
    auto json_str = cJSON_PrintUnformatted(root);
    std::string message(json_str);
    cJSON_free(json_str);
    cJSON_Delete(root);
    return message;
}

void WebsocketProtocol::ParseServerHello(const cJSON* root) {
    auto transport = cJSON_GetObjectItem(root, "transport");
    if (transport == nullptr || strcmp(transport->valuestring, "websocket") != 0) {
        ESP_LOGE(TAG, "Unsupported transport: %s", transport->valuestring);
        return;
    }

    auto session_id = cJSON_GetObjectItem(root, "session_id");
    if (cJSON_IsString(session_id)) {
        session_id_ = session_id->valuestring;
        ESP_LOGI(TAG, "Session ID: %s", session_id_.c_str());
    }

    auto audio_params = cJSON_GetObjectItem(root, "audio_params");
    if (cJSON_IsObject(audio_params)) {
        auto sample_rate = cJSON_GetObjectItem(audio_params, "sample_rate");
        if (cJSON_IsNumber(sample_rate)) {
            server_sample_rate_ = sample_rate->valueint;
        }
        auto frame_duration = cJSON_GetObjectItem(audio_params, "frame_duration");
        if (cJSON_IsNumber(frame_duration)) {
            server_frame_duration_ = frame_duration->valueint;
        }
    }

    xEventGroupSetBits(event_group_handle_, WEBSOCKET_PROTOCOL_SERVER_HELLO_EVENT);
}
