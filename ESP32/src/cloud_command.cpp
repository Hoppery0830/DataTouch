/**
 * @file cloud_command.cpp
 * @brief 通过 WSS 接收命令和回传 STM32 状态、结果，通过 HTTPS 上传遥测。
 */
#include "telemetry.h"
#include "visual_result.h"
#include "tactile_result.h"
#include "cloud_command.h"
#include "cloud_wake.h"

#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <atomic>
#include <stdlib.h> // strtoull
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <freertos/queue.h>
#include <freertos/semphr.h>

#include "cloud_upload.h" // 复用：配置快照 / 是否联网 / 时间是否同步

// ============================================================
//  内部状态（文件作用域）
// ============================================================
namespace
{

// ---- 线程通道 ----
SemaphoreHandle_t s_mtx = nullptr; // 只保护 s_enabled（可能被非云任务线程读写）
QueueHandle_t s_cmdQ = nullptr; // WSS / HTTP → 主 loop：待执行命令
QueueHandle_t s_ackQ = nullptr; // 主 loop → 云任务：待发回执

// ---- 运行期开关 ----
bool s_enabled = (CLOUD_CMD_ENABLE != 0);

// ---- 轮询状态机（只被 cloudTask 读写）----
uint32_t s_nextPollMs = 0; // 下一次允许轮询的时刻（millis）
uint32_t s_failCount = 0; // 连续失败次数（决定退避档位）
bool s_offlineLogged = false; // 离线提示只打一次，避免刷屏

// ---- 去重表：最近处理过的命令 id（环形；只被主 loop 读写）----
char s_recent[CLOUD_CMD_RECENT_LEN][CLOUD_CMD_ID_LEN] = {};
uint8_t s_recentHead = 0;
char s_recentResult[CLOUD_CMD_RECENT_LEN][CLOUD_CMD_RESULT_LEN] = {};
remote_status_t s_motorStatus{ RC_IDLE, 255, 0, 0, 0 };
bool s_motorAlive = false;
uint32_t s_motorUpdated = 0;

// ---- 统计（只被 cloudTask 写；便于现场自检，有活动时每 60s 打一行）----
std::atomic<uint32_t> s_cntApplied{0}, s_cntUnknown{0}, s_cntDup{0}, s_cntExpired{0};
std::atomic<uint32_t> s_cntAckOk{0};
uint32_t s_cntPollOk = 0, s_cntPollFail = 0;
uint32_t s_statLogMs = 0;
std::atomic<bool> s_statDirty{false};

// 回执消息（POD，供 FreeRTOS 队列按值拷贝）
struct AckMsg {
    uint32_t queuedMs;
    char id[CLOUD_CMD_ID_LEN];
    char result[CLOUD_CMD_RESULT_LEN];
};

// 解析出来的一条原始命令（应用前还可能被过期/去重拦掉）
struct RawCmd {
    char id[CLOUD_CMD_ID_LEN];
    char cmd[CLOUD_CMD_NAME_LEN];
    bool viaWss;
    uint32_t receivedMs;
    bool hasTs; // 响应里是否带时间戳
    uint64_t ts; // 原始时间戳（可能是秒或毫秒，判断时再归一化）
};


// ============================================================
//  小工具（与 cloud_upload.cpp 同风格；static/匿名命名空间 → 不产生符号冲突）
// ============================================================

// millis() 环绕安全的"到点判断"
static inline bool timeReached(uint32_t now, uint32_t due)
{
    return (int32_t)(now - due) >= 0;
}

// 截断拷贝（保证 NUL 结尾；源可能是云端字符串）
static void copyTrunc(char *dst, size_t n, const String &src)
{
    if (n == 0)
        return;
    size_t len = src.length();
    if (len > n - 1)
        len = n - 1;
    if (len > 0)
        memcpy(dst, src.c_str(), len);
    dst[len] = '\0';
}

// JSON 字符串转义（token 里可能有引号/反斜杠；与上传模块保持同样的保守写法）
static String jsonEsc(const char *s)
{
    String o;
    if (!s)
        return o;
    o.reserve(strlen(s) + 8);
    for (const char *p = s; *p; ++p) {
        unsigned char c = (unsigned char)*p;
        if (c == '"' || c == '\\') {
            o += '\\';
            o += (char)c;
        } else if (c < 0x20) {
            o += ' ';
        } else {
            o += (char)c;
        }
    }
    return o;
}

// 截断长文本（响应体打日志用）
static String brief(const String &s, size_t maxLen = 160)
{
    String t = s;
    t.replace('\n', ' ');
    t.replace('\r', ' ');
    if (t.length() > maxLen)
        t = t.substring(0, maxLen) + "...";
    return t;
}

// ============================================================
//  命令 URL 推导
//  ------------------------------------------------------------
//  规则：把"上传 URL"里的 deviceUpload 换成 deviceCommand。
//    ① 严格后缀：.../deviceUpload → .../deviceCommand（主路径）；
//    ② 兜底：整串里最后一次出现 deviceUpload 的位置替换（兼容带 query 的地址）；
//    ③ 都匹配不到 → 用编译期兜底宏 CLOUD_COMMAND_URL。
//  上传 URL 可在设备网页 /cloud 改（NVS），所以命令 URL 会**跟着变**，无需新增配置项。
//  [不必持锁] 只读传进来的副本（调用方用 cloudUploadGetConfig() 取快照）
// ============================================================
static String deriveCommandUrl(const String &uploadUrl)
{
    String u = uploadUrl;
    u.trim();
    if (u.length() == 0)
        return String(CLOUD_COMMAND_URL);
    while (u.endsWith("/"))
        u.remove(u.length() - 1); // 去掉末尾多余的 '/'

    const char *kUp = "deviceUpload";
    const char *kCmd = "deviceCommand";

    // ① 严格后缀匹配（推荐形态：https://host/deviceUpload）
    String suffix = String("/") + kUp;
    if (u.endsWith(suffix)) {
        u.remove(u.length() - suffix.length());
        return u + "/" + kCmd;
    }
    // ② 兜底：地址里任意位置出现 deviceUpload（例如带 ?a=1 的地址）
    int i = u.lastIndexOf(kUp);
    if (i >= 0) {
        return u.substring(0, i) + kCmd +
               u.substring(i + (int)strlen(kUp)); // 越界时 substring 返回空串
    }
    // ③ 完全匹配不到 → 编译期兜底宏
    return String(CLOUD_COMMAND_URL);
}

// ============================================================
//  极简 JSON（只为组包/取值，不引入 JSON 库）
// ============================================================

static bool parseJsonInt(const String &s, const char *key, long &out)
{
    String pat = String("\"") + key + "\"";
    int i = s.indexOf(pat);
    if (i < 0)
        return false;
    i = s.indexOf(':', i + (int)pat.length());
    if (i < 0)
        return false;
    i++;
    while (i < (int)s.length() && (s[i] == ' ' || s[i] == '\t'))
        i++;
    bool neg = false;
    if (i < (int)s.length() && s[i] == '-') {
        neg = true;
        i++;
    }
    if (i >= (int)s.length() || s[i] < '0' || s[i] > '9')
        return false;
    long v = 0;
    while (i < (int)s.length() && s[i] >= '0' && s[i] <= '9') {
        v = v * 10 + (s[i] - '0');
        i++;
    }
    out = neg ? -v : v;
    return true;
}

// 判断 "key":false（用于识别 {"ok":false,...}；只在 key 后面紧跟 ':' 时才算命中）
static bool jsonBoolIsFalse(const String &s, const char *key)
{
    String pat = String("\"") + key + "\"";
    int i = s.indexOf(pat);
    while (i >= 0) {
        int j = i + (int)pat.length();
        while (j < (int)s.length() && (s[j] == ' ' || s[j] == '\t' ||
                                       s[j] == '\n' || s[j] == '\r'))
            j++;
        if (j < (int)s.length() && s[j] == ':') {
            j++;
            while (j < (int)s.length() && (s[j] == ' ' || s[j] == '\t' ||
                                           s[j] == '\n' || s[j] == '\r'))
                j++;
            return s.startsWith("false", (unsigned int)j);
        }
        i = s.indexOf(pat, i + 1);
    }
    return false;
}

// 找 "key" 后面的值的起始位置（跳过空白）
static bool jsonFindKey(const String &s, const char *key, int from, int &valPos)
{
    String pat = String("\"") + key + "\"";
    int i = s.indexOf(pat, from);
    if (i < 0)
        return false;
    i = s.indexOf(':', i + (int)pat.length());
    if (i < 0)
        return false;
    i++;
    while (i < (int)s.length() && (s[i] == ' ' || s[i] == '\t' ||
                                   s[i] == '\n' || s[i] == '\r'))
        i++;
    valPos = i;
    return true;
}

// 取 pos 处的标量：带引号的字符串（做简单反转义）或裸数字/true/false
static String jsonValueAt(const String &s, int pos)
{
    if (pos < 0 || pos >= (int)s.length())
        return String("");
    if (s[pos] == '"') {
        String o;
        o.reserve(24);
        for (int i = pos + 1; i < (int)s.length(); i++) {
            char c = s[i];
            if (c == '\\' && i + 1 < (int)s.length()) {
                o += s[i + 1];
                i++;
                continue;
            }
            if (c == '"')
                break;
            o += c;
        }
        return o;
    }
    int i = pos;
    while (i < (int)s.length()) {
        char c = s[i];
        if (c == ',' || c == '}' || c == ']' || c == ' ' || c == '\t' ||
            c == '\n' || c == '\r')
            break;
        i++;
    }
    return s.substring(pos, i);
}

// 取 "key" 的标量值（在 [from, end) 范围内找第一个）
static String jsonScalar(const String &s, const char *key, int from = 0)
{
    int p = 0;
    if (!jsonFindKey(s, key, from, p))
        return String("");
    return jsonValueAt(s, p);
}

// ============================================================
//  白名单 / 去重 / 过期
// ============================================================

// 命令白名单：只认这 7 个（与网页按钮一致；安全命令，不含任何"标定/擦除"类操作）
//   · 状态类：arm / start / stop / reset      → 主 loop 改 g_state + 发 FRAME_CMD
//   · 模式类：mode_press / mode_rub / mode_slide → 主 loop 改 g_actionMode + 发 FRAME_ACTION
//              （模式号映射：mode_press→0(PRESS)、mode_rub→1(RUB)、mode_slide→2(SLIDE)，
//                映射在 main.cpp 的 handleCommand() 里做；**模式命令不改 g_state**）
static const char *const kWhitelist[] = {
    "arm", "start", "stop", "reset",
    "mode_press", "mode_rub", "mode_slide"
};



// 是否最近处理过（同一 id 只执行一次；云端重投时只补 ack）
static int recentIndex(const char *id)
{
    for (int i = 0; i < CLOUD_CMD_RECENT_LEN; ++i)
        if (s_recent[i][0] && strcmp(s_recent[i], id) == 0)
            return i;
    return -1;
}

static void recentAdd(const char *id)
{
    if (!id || !*id)
        return;
    strlcpy(s_recent[s_recentHead], id, sizeof(s_recent[s_recentHead]));
    s_recentResult[s_recentHead][0] = 0;
    s_recentHead = (uint8_t)((s_recentHead + 1) % CLOUD_CMD_RECENT_LEN);
}

// 本地过期兜底：仅当响应带时间戳且本地 SNTP 已同步时才判断，判不准就不判（避免误杀）。
// 兼容 10 位(秒) / 13 位(毫秒) 两种写法；疑似"开机毫秒"等不合理值直接不判。
static bool cmdIsExpired(const RawCmd &c)
{
    if (!c.hasTs)
        return false;
    if (!cloudUploadTimeSynced())
        return false; // 本地时间不可信 → 交给云端 60s 与去重兜底
    uint64_t ts = c.ts;
    if (ts >= 100000000000ULL) { // 13 位 → epoch 毫秒
        // 原样使用
    } else if (ts >= 1000000000ULL) { // 10 位 → epoch 秒
        ts *= 1000ULL;
    } else {
        return false; // 既不是秒也不是毫秒 → 不判
    }
    uint64_t now = cloudUploadNowMs();
    if (now == 0)
        return false;
    if (ts >= now)
        return false; // 云端时钟略快时，避免无符号年龄减法下溢
    return (now - ts) > (uint64_t)CLOUD_CMD_MAX_AGE_MS;
}

// ============================================================
//  HTTPS POST（云任务独占；同一命令地址复用长连接）
//  [不持锁] 调用方保证：传进来的是配置副本，且此时没有任何锁
// ============================================================
struct CmdHttpOut {
    bool ok; // 业务成功（2xx 且 code==0 且 ok!=false）
    int code; // HTTPClient 返回码（<0 = 连接/超时类错误）
    uint32_t costMs;
    String resp; // 响应体（截断后仅用于日志/解析）
    String err; // 失败原因
};

static CmdHttpOut cmdHttpPost(const String &url, const String &body)
{
    CmdHttpOut o;
    o.ok = false;
    o.code = 0;
    o.costMs = 0;
    o.resp = "";
    o.err = "";

    if (url.length() == 0) {
        o.err = "URL 为空";
        return o;
    }

    // HTTPClient retries partial payload writes. Bound each TLS write so a
    // telemetry batch does not require a full-size TLS output record.
    class CommandTlsClient : public WiFiClientSecure {
        size_t write(const uint8_t *data, size_t size) override {
            return WiFiClientSecure::write(data, size > 1024 ? 1024 : size);
        }
    };
    // Reuse the cloud task connection for telemetry and experiment uploads.
    static CommandTlsClient client;
    static HTTPClient http;
    static String previousUrl;
    if (url != previousUrl) {
        client.stop();
        previousUrl = url;
    }
    // ⚠ 与上传同一个 MVP 取舍：setInsecure() 不校验服务器证书。正式版应改为
    //   client.setCACert(ROOT_CA_PEM); 或 setFingerprint(...) 做指纹校验。
    client.setInsecure();
    client.setHandshakeTimeout(CLOUD_CMD_TLS_HANDSHAKE_TIMEOUT_S); // 单位: 秒

    http.setConnectTimeout(CLOUD_CMD_CONNECT_TIMEOUT_MS); // 单位: 毫秒
    http.setTimeout(CLOUD_CMD_RESPONSE_TIMEOUT_MS); // 单位: 毫秒
    http.setReuse(true);

    if (!http.begin(client, url)) {
        o.err = "http.begin 失败(URL 无效?)";
        return o;
    }
    http.addHeader("Content-Type", "application/json");

    uint32_t t0 = millis();
    // Arduino HTTPClient takes String by value. The buffer overload only reads it.
    int code = http.POST(reinterpret_cast<uint8_t *>(const_cast<char *>(body.c_str())), body.length());
    if (code == HTTPC_ERROR_SEND_PAYLOAD_FAILED) {
        Serial.printf("[CMD] POST write failed: bytes=%u heap=%u\n",
                      (unsigned)body.length(), ESP.getFreeHeap());
    }
    if (code > 0)
        o.resp = http.getString();
    // Discard failed or partially consumed connections before the next POST.
    const bool incomplete = code > 0 && (o.resp.isEmpty() ||
        (http.getSize() >= 0 && o.resp.length() != (size_t)http.getSize()));
    if (code <= 0 || incomplete)
        client.stop();
    http.end();
    o.costMs = millis() - t0;
    o.code = code;
    if (incomplete) {
        o.err = "incomplete HTTP response";
        return o;
    }

    if (code <= 0) {
        o.err = String("网络或超时(HTTPClient=") + code + ")";
        return o;
    }
    if (code < 200 || code >= 300) {
        o.err = String("HTTP ") + code;
        return o;
    }
    long biz = 0;
    if (parseJsonInt(o.resp, "code", biz) && biz != 0) {
        o.err = String("业务失败 code=") + biz;
        return o;
    }
    if (jsonBoolIsFalse(o.resp, "ok")) {
        o.err = "业务失败 ok=false";
        return o;
    }
    o.ok = true;
    return o;
}

// ============================================================
//  组包
// ============================================================
static String statusMessage()
{
    remote_status_t status;
    bool alive;
    uint32_t updated;
    xSemaphoreTake(s_mtx, portMAX_DELAY);
    status = s_motorStatus;
    alive = s_motorAlive;
    updated = s_motorUpdated;
    xSemaphoreGive(s_mtx);
    alive = alive && millis() - updated < 2000;
    char snapshot[180];
    snprintf(snapshot, sizeof(snapshot), "{\"action\":\"status\",\"status\":{\"alive\":%s,\"state\":%u,\"mode\":%u,\"stage\":%u,\"online\":%u,\"fault\":%u}}", alive ? "true" : "false", status.state, status.mode, status.stage, status.online, status.fault);
    return String(snapshot);
}

// ============================================================
//  回执队列：主 loop 投递（另一个线程）→ 云任务取出后 HTTP POST
// ============================================================

// [线程安全] 可从任意线程调用：只做 xQueueSend（非阻塞）
static void ackQueuePush(const char *id, const char *result)
{
    if (!id || !*id) { // 没有 id 就没法回执，只提示
        Serial.println("[CMD] ! ack 缺少 id，已跳过（不影响本地命令执行）");
        return;
    }
    if (!s_ackQ) {
        Serial.println("[CMD] ! 回执队列未初始化，ack 丢失");
        return;
    }

    AckMsg m = {};
    m.queuedMs = millis();
    copyTrunc(m.id, sizeof(m.id), String(id));
    copyTrunc(m.result, sizeof(m.result), String(result && *result ? result : "ok"));

    // 非阻塞投递：队列满则丢最旧一条（保证网页/云端看到的是最新回执，不阻塞主 loop）
    if (xQueueSend(s_ackQ, &m, 0) != pdTRUE) {
        AckMsg old;
        xQueueReceive(s_ackQ, &old, 0);
        xQueueSend(s_ackQ, &m, 0);
    }
}

// Only the WSS task owns this in-flight receipt, including across reconnects.
static AckMsg awaitingStore{};
static uint32_t nextAckAttempt;
// ============================================================
//  单条命令处理（主 loop 内）
// ============================================================
static bool prepareCommand(const RawCmd &c, CloudCmdMsg &out)
{
    // A late fallback delivery must preserve the result of the original command.
    const int index = recentIndex(c.id);
    if (index >= 0) {
        ++s_cntDup;
        s_statDirty = true;
        if (s_recentResult[index][0]) ackQueuePush(c.id, s_recentResult[index]);
        return false;
    }
    // ① 白名单：不在名单里的一律忽略（并回 unknown，让云端把该条标成失败原因可见）
    if (!cloudCommandIsWhitelisted(c.cmd)) {
        s_cntUnknown++;
        s_statDirty = true;
        Serial.printf("[CMD] 忽略未知命令: '%s' (id=%s) → ack unknown\n", c.cmd, c.id);
        ackQueuePush(c.id, "unknown");
        return false;
    }
    // ② 过期兜底（云端已保证 60s；这里只在能确定时才拦）
    if (cmdIsExpired(c)) {
        s_cntExpired++;
        s_statDirty = true;
        Serial.printf("[CMD] 忽略过期命令: %s (id=%s ts=%llu) → ack expired\n",
                      c.cmd, c.id, (unsigned long long)c.ts);
        ackQueuePush(c.id, "expired");
        return false;
    }
    recentAdd(c.id);
    strlcpy(out.id, c.id, sizeof(out.id));
    strlcpy(out.cmd, c.cmd, sizeof(out.cmd));
    ++s_cntApplied;
    s_statDirty = true;
    if (c.viaWss) Serial.printf("[CMD] WSS cmd %s id=%s queueMs=%lu\n", c.cmd, c.id,
                                (unsigned long)(millis() - c.receivedMs));
    return true;
}

// ============================================================
//  一次轮询（云任务内）
// ============================================================
/** @brief 仅在云端返回同一实验令牌的持久化确认后标记已上传。 */
static void uploadVisualOnce()
{
    String device,token;
    String result=visualNext(device,token);
    if(!result.length())return;
    CloudConfig cfg=cloudUploadGetConfig();
    String body="{\"action\":\"visualResult\",\"token\":\""+jsonEsc(cfg.token.c_str())+
        "\",\"deviceId\":\""+jsonEsc(device.c_str())+"\",\"visual\":"+result+"}";
    CmdHttpOut reply=cmdHttpPost(deriveCommandUrl(cfg.url),body);
    if(reply.ok && jsonScalar(reply.resp,"visualAck")==token) visualUploaded(device,token);
    else Serial.printf("[VISION] awaiting database confirmation token=%s http=%d error=%s code=%s message=%s\n",token.c_str(),reply.code,reply.err.c_str(),jsonScalar(reply.resp,"code").c_str(),jsonScalar(reply.resp,"message").c_str());
}

static void uploadTactileOnce()
{
    String device,token;
    String result=tactileNext(device,token);
    if(!result.length())return;
    CloudConfig cfg=cloudUploadGetConfig();
    String body="{\"action\":\"tactileResult\",\"token\":\""+jsonEsc(cfg.token.c_str())+
        "\",\"deviceId\":\""+jsonEsc(device.c_str())+"\",\"tactile\":"+result+"}";
    CmdHttpOut reply=cmdHttpPost(deriveCommandUrl(cfg.url),body);
    if(reply.ok && jsonScalar(reply.resp,"tactileAck")==token) tactileUploaded(device,token);
    else Serial.printf("[TACTILE] awaiting database confirmation token=%s http=%d error=%s code=%s message=%s\n",token.c_str(),reply.code,reply.err.c_str(),jsonScalar(reply.resp,"code").c_str(),jsonScalar(reply.resp,"message").c_str());
}

static uint32_t pollBackoffFor(uint32_t fails)
{
    if (fails == 0)
        return 0;
    uint32_t wait = (uint32_t)CLOUD_CMD_POLL_MS;
    for (uint32_t i = 1; i < fails && wait < (uint32_t)CLOUD_CMD_MAX_BACKOFF_MS; i++) {
        wait *= 2;
        if (wait > (uint32_t)CLOUD_CMD_MAX_BACKOFF_MS)
            break;
    }
    return wait > (uint32_t)CLOUD_CMD_MAX_BACKOFF_MS ? (uint32_t)CLOUD_CMD_MAX_BACKOFF_MS : wait;
}

static void uploadTelemetryOnce()
{
    // ---- 锁内取配置副本（cloudUploadGetConfig 内部自带互斥量）→ 锁外做网络 ----
    CloudConfig cfg = cloudUploadGetConfig();
    String url = deriveCommandUrl(cfg.url);
    String body = "{\"action\":\"telemetry\",\"deviceId\":\"" + jsonEsc(cfg.deviceId.c_str()) +
                  "\",\"token\":\"" + jsonEsc(cfg.token.c_str()) + "\",\"telemetry\":" + telemetryJson() + "}";

    CmdHttpOut r = cmdHttpPost(url, body); // 锁外有界阻塞（4s/6s/4s）
    if (!r.ok) {
        s_cntPollFail++;
        s_statDirty = true;
        s_failCount++;
        uint32_t waitMs = pollBackoffFor(s_failCount);
        s_nextPollMs = millis() + waitMs;
        // 不刷屏：第 1 次失败 + 之后每 10 次失败才打印
        if (s_failCount == 1 || (s_failCount % 10) == 0) {
            Serial.printf("[CMD] ! 遥测上传失败(%s HTTP %d, %lums)，%lus 后重试\n",
                          r.err.c_str(), r.code, (unsigned long)r.costMs,
                          (unsigned long)(waitMs / 1000));
            if (r.resp.length() > 0) {
                Serial.printf("[CMD] 云端响应: %s\n", brief(r.resp).c_str());
            }
        }
        return;
    }

    String telemetryError = jsonScalar(r.resp, "telemetryError");
    if (telemetryError.length())
        Serial.printf("[TELEMETRY] %s\n", telemetryError.c_str());
    s_cntPollOk++;
    s_statDirty = true;
    if (s_failCount > 0) { // 从失败恢复：打一行，便于现场判断
        Serial.printf("[CMD] 遥测上传已恢复(HTTP %d, %lums)\n", r.code, (unsigned long)r.costMs);
        s_failCount = 0;
    }

}

// [云任务] 有活动时每 60s 打一行统计（现场不看云端也能确认模块在跑）
static void statTick()
{
    uint32_t now = millis();
    if (s_statLogMs == 0) {
        s_statLogMs = now;
        return;
    }
    if ((uint32_t)(now - s_statLogMs) < 60000UL)
        return;
    s_statLogMs = now;
    if (!s_statDirty.exchange(false))
        return;
    Serial.printf("[CMD] 统计: 遥测成功 %lu/失败 %lu | 执行 %lu 未知 %lu 重复 %lu 过期 %lu | WSS回执 %lu\n",
                  (unsigned long)s_cntPollOk, (unsigned long)s_cntPollFail,
                  (unsigned long)s_cntApplied, (unsigned long)s_cntUnknown,
                  (unsigned long)s_cntDup, (unsigned long)s_cntExpired,
                  (unsigned long)s_cntAckOk);
}

} // namespace

// ============================================================
//  对外接口实现
// ============================================================

bool cloudCommandIsWhitelisted(const char *cmd)
{
    if (!cmd || !*cmd)
        return false;
    for (size_t i = 0; i < sizeof(kWhitelist) / sizeof(kWhitelist[0]); i++) {
        if (strcmp(cmd, kWhitelist[i]) == 0)
            return true;
    }
    return false;
}

bool cloudCommandQueueFrame(const uint8_t *data, size_t length)
{
    if (!s_cmdQ || !cloudCommandEnabled() || length >= 64 || !length ||
        memchr(data, 0, length)) return false;
    char frame[64];
    memcpy(frame, data, length);
    frame[length] = 0;
    RawCmd c{};
    char expiry[14], extra;
    if (sscanf(frame, "%11s %39s %13[0-9]%c", c.cmd, c.id, expiry, &extra) != 3 ||
        strlen(expiry) != 13 || strlen(c.id) < 24 || strlen(c.id) > 32 ||
        strspn(c.id,"0123456789abcdef") != strlen(c.id) ||
        !cloudCommandIsWhitelisted(c.cmd)) return false;
    const uint64_t deadline = strtoull(expiry, nullptr, 10);
    if (!cloudUploadTimeSynced() || deadline < 60000ULL) return false;
    c.ts = deadline - 60000ULL;
    c.hasTs = true;
    c.viaWss = true;
    c.receivedMs = millis();
    if (xQueueSend(s_cmdQ, &c, 0) != pdTRUE) ackQueuePush(c.id, "busy");
    return true;
}

String cloudCommandReadyMessage() {
    nextAckAttempt = millis();
    const CloudConfig cfg = cloudUploadGetConfig();
    return "{\"action\":\"ready\",\"token\":\"" + jsonEsc(cfg.token.c_str()) + "\"}";
}

String cloudCommandStatusMessage() { return statusMessage(); }

String cloudCommandNextReceipt() {
    if (!awaitingStore.id[0] && (!s_ackQ || xQueueReceive(s_ackQ, &awaitingStore, 0) != pdTRUE))
        return String();
    if (!timeReached(millis(), nextAckAttempt)) return String();
    nextAckAttempt = millis() + 3000;
    return "{\"action\":\"ack\",\"id\":\"" + jsonEsc(awaitingStore.id) +
           "\",\"result\":\"" + jsonEsc(awaitingStore.result) + "\"}";
}

void cloudCommandStored(const String &confirmation) {
    if (!awaitingStore.id[0] || confirmation != String("stored ") + awaitingStore.id + " " + awaitingStore.result)
        return;
    Serial.printf("[CMD] WSS receipt stored: id=%s result=%s elapsedMs=%lu\n",
                  awaitingStore.id, awaitingStore.result, (unsigned long)(millis()-awaitingStore.queuedMs));
    awaitingStore = {};
    nextAckAttempt = millis();
    ++s_cntAckOk;
}

void cloudCommandInit()
{
    // ---- 队列/锁先建好（必须在 cloudTask 启动之前、主 loop 第一次 Take 之前）----
    if (!s_mtx)
        s_mtx = xSemaphoreCreateMutex();
    if (!s_cmdQ)
        s_cmdQ = xQueueCreate(CLOUD_CMD_QUEUE_LEN, sizeof(RawCmd));
    if (!s_ackQ)
        s_ackQ = xQueueCreate(CLOUD_CMD_ACKQ_LEN, sizeof(AckMsg));

    // ---- 打印开关状态与推导出的命令 URL（免看代码就能确认链路）----
    CloudConfig cfg = cloudUploadGetConfig();
    String url = deriveCommandUrl(cfg.url);
    Serial.println("[CMD] ===== 远程命令(云→ESP32→STM32) 初始化 =====");
    Serial.printf("[CMD] 开关: %s (编译期 CLOUD_CMD_ENABLE=%d)\n",
                  s_enabled ? "开启：按白名单执行远程命令" : "关闭：连 poll 都不发(远程控制面完全切断)",
                  (int)(CLOUD_CMD_ENABLE ? 1 : 0));
    Serial.printf("[CMD] 上传URL : %s\n", cfg.url.c_str());
    Serial.printf("[CMD] 命令URL : %s  ← %s\n", url.c_str(),
                  (url == String(CLOUD_COMMAND_URL)) ? "编译期宏兜底(上传URL里没匹配到 deviceUpload)" : "由上传URL推导(改 /cloud 的上传地址会跟着变)");
    Serial.printf("[CMD] 控制: WSS | HTTPS 遥测间隔: %dms | 超时: 连接%dms/TLS%ds/响应%dms | 白名单: arm,start,stop,reset,mode_press,mode_rub,mode_slide\n",
                  (int)CLOUD_CMD_POLL_MS, (int)CLOUD_CMD_CONNECT_TIMEOUT_MS,
                  (int)CLOUD_CMD_TLS_HANDSHAKE_TIMEOUT_S, (int)CLOUD_CMD_RESPONSE_TIMEOUT_MS);
    Serial.printf("[CMD] 队列: 命令 %d 条 / 回执 %d 条 | 去重表 %d 条 | 本地过期兜底 %dms\n",
                  (int)CLOUD_CMD_QUEUE_LEN, (int)CLOUD_CMD_ACKQ_LEN,
                  (int)CLOUD_CMD_RECENT_LEN, (int)CLOUD_CMD_MAX_AGE_MS);
    if (!s_cmdQ || !s_ackQ) {
        Serial.println("[CMD] ! 队列创建失败(内存不足)：远程命令将不可用，既有功能不受影响");
    }
    if (cfg.token == "REPLACE_ME") {
        Serial.println("[CMD] ! token 仍是占位值 REPLACE_ME：云函数会拒绝，先用 /cloud 页写入真实 token");
    }
    if (!s_enabled) {
        Serial.println("[CMD] 提示: 如需开启远程控制，把 platformio.ini 的 -DCLOUD_CMD_ENABLE 设为 1（默认即 1）");
    }
}

void cloudCommandLoop()
{
    visualStore(cloudUploadGetConfig().deviceId);
    tactileStore(cloudUploadGetConfig().deviceId);
    statTick(); // 有活动时每 60s 一行统计（非阻塞，纯串口）

    // ---- ① 没联网：跳过（退避），联网后立刻恢复；回执留在队列里，等联网再补发 ----
    //      这样断网期间不会白白等 4s 连接超时，也不会把还没发出去的回执丢掉。
    if (!cloudUploadIsOnline()) {
        if (!s_offlineLogged) {
            s_offlineLogged = true;
            Serial.println("[CMD] 未联网(或配网中)：暂停遥测上传，联网后自动恢复");
        }
        s_nextPollMs = millis(); // 联网恢复后立刻轮询，不背退避
        s_failCount = 0;
        return;
    }
    if (s_offlineLogged) {
        s_offlineLogged = false;
        Serial.println("[CMD] 网络已恢复：继续轮询远程命令");
        s_nextPollMs = millis();
    }

    if (!timeReached(millis(), s_nextPollMs)) return;
    s_nextPollMs = millis() + CLOUD_CMD_POLL_MS;
    uploadTelemetryOnce();
    static bool tactileTurn=false;
    tactileTurn=!tactileTurn;
    if(tactileTurn) uploadTactileOnce();
    else uploadVisualOnce(); // 锁外有界阻塞（连接 4s / TLS 6s / 响应 4s）
}

bool cloudCommandTake(CloudCmdMsg &out)
{
    RawCmd c{};
    for (int i = 0; i < CLOUD_CMD_QUEUE_LEN && s_cmdQ && xQueueReceive(s_cmdQ, &c, 0) == pdTRUE; ++i) {
        if (c.viaWss && !cloudCommandEnabled()) continue;
        if (prepareCommand(c, out)) return true;
    }
    return false;
}

void cloudCommandAckResult(const char *id, const char *result)
{
    if (!id || !*id) return;
    const char *value = result && *result ? result : "ok";
    const int index = recentIndex(id);
    if (index >= 0) strlcpy(s_recentResult[index], value, sizeof(s_recentResult[index]));
    ackQueuePush(id, value);
}

bool cloudCommandEnabled()
{
    if (!s_mtx)
        return s_enabled; // 极早期(Init 之前)按无锁读处理
    xSemaphoreTake(s_mtx, portMAX_DELAY);
    bool en = s_enabled;
    xSemaphoreGive(s_mtx);
    return en;
}

void cloudCommandSetEnabled(bool en)
{
    if (s_mtx)
        xSemaphoreTake(s_mtx, portMAX_DELAY);
    bool changed = (s_enabled != en);
    s_enabled = en;
    if (s_mtx)
        xSemaphoreGive(s_mtx);
    if (changed) {
        Serial.printf("[CMD] 远程控制已%s\n", en ? "开启" : "关闭(不再轮询, 已排队的命令仍会执行)");
    }
}

String cloudCommandUrlText()
{
    CloudConfig cfg = cloudUploadGetConfig(); // 内部自带互斥量，锁内取副本
    return deriveCommandUrl(cfg.url);
}

void cloudCommandSetStatus(const remote_status_t &status, bool alive)
{
    if (!s_mtx)
        return;
    xSemaphoreTake(s_mtx, portMAX_DELAY);
    s_motorStatus = status;
    s_motorAlive = alive;
    s_motorUpdated = millis();
    xSemaphoreGive(s_mtx);
}
