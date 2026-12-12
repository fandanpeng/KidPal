#ifndef _WEBSOCKET_PROTOCOL_H_
#define _WEBSOCKET_PROTOCOL_H_


#include "protocol.h"

#include <web_socket.h>
#include <freertos/FreeRTOS.h>
#include <freertos/event_groups.h>

#define WEBSOCKET_PROTOCOL_SERVER_HELLO_EVENT (1 << 0)

class WebsocketProtocol : public Protocol {
public:
    WebsocketProtocol();
    ~WebsocketProtocol();

    bool Start() override;
    bool SendAudio(std::unique_ptr<AudioStreamPacket> packet) override;
    bool OpenAudioChannel() override;
    void CloseAudioChannel() override;
    bool IsAudioChannelOpened() const override;

private:
    EventGroupHandle_t event_group_handle_;
    std::unique_ptr<WebSocket> websocket_;
    /* 协议版本钉为代码常量 1（261212-ws-protocol-version-pin / ARQ-260906）：线上网关
     * 恒讲版本 1，不再从设备存储读取 version 覆写——存储里被误写的其它值一律忽略（见
     * OpenAudioChannel 的告警）。v2/v3 帧分支保留但不再可达。 */
    static constexpr int kProtocolVersion = 1;
    /* [S7] 本地主动关分类标记（261010-device-reconnect-on-server-close）: Application
     * 主动 CloseAudioChannel 置位——OnDisconnected 据此把「本地主动关」与「服务端/
     * 网络侧断」分流（本地关不触发 A 路径自动重连; 分类互斥的协议层载体）。 */
    bool local_close_pending_ = false;

    void ParseServerHello(const cJSON* root);
    bool SendText(const std::string& text) override;
    std::string GetHelloMessage();
};

#endif
