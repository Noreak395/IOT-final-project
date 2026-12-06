
#include "esp_camera.h"
#include <WiFi.h>
#include "esp_http_server.h"

// ==========================================
// WIFI CONFIGURATION
// ==========================================

const char* ssid = "Sima pich";
const char* password = "077366805";

// ==========================================
// AI THINKER ESP32-CAM PIN CONFIGURATION
// ==========================================

#define PWDN_GPIO_NUM     32
#define RESET_GPIO_NUM    -1
#define XCLK_GPIO_NUM      0
#define SIOD_GPIO_NUM     26
#define SIOC_GPIO_NUM     27

#define Y9_GPIO_NUM       35
#define Y8_GPIO_NUM       34
#define Y7_GPIO_NUM       39
#define Y6_GPIO_NUM       36
#define Y5_GPIO_NUM       21
#define Y4_GPIO_NUM       19
#define Y3_GPIO_NUM       18
#define Y2_GPIO_NUM        5

#define VSYNC_GPIO_NUM    25
#define HREF_GPIO_NUM     23
#define PCLK_GPIO_NUM     22

// ==========================================
// STREAM CONFIGURATION
// ==========================================

httpd_handle_t camera_httpd = NULL;
httpd_handle_t stream_httpd = NULL;

static const char* STREAM_CONTENT_TYPE =
    "multipart/x-mixed-replace;boundary=frame";

static const char* STREAM_BOUNDARY = "\r\n--frame\r\n";

static const char* STREAM_PART =
    "Content-Type: image/jpeg\r\nContent-Length: %u\r\n\r\n";

// ==========================================
// CAMERA WEBPAGE
// ==========================================

static esp_err_t index_handler(httpd_req_t *req) {

    const char* html =
        "<html>"
        "<head><title>ESP32-CAM Workout Assistant</title></head>"
        "<body style='text-align:center;'>"
        "<h2>ESP32-CAM Workout Assistant</h2>"
        "<img src='http://%s:81/stream' width='640'>"
        "</body>"
        "</html>";

    String page =
        "<html><body style='text-align:center;'>"
        "<h2>ESP32-CAM Workout Assistant</h2>"
        "<img src='/stream' width='640'>"
        "</body></html>";

    httpd_resp_set_type(req, "text/html");
    return httpd_resp_send(req, page.c_str(), page.length());
}

// ==========================================
// CAMERA STREAM HANDLER
// ==========================================

static esp_err_t stream_handler(httpd_req_t *req) {

    camera_fb_t *fb = NULL;
    esp_err_t res = ESP_OK;

    res = httpd_resp_set_type(req, STREAM_CONTENT_TYPE);

    if (res != ESP_OK) {
        return res;
    }

    httpd_resp_set_hdr(
        req,
        "Access-Control-Allow-Origin",
        "*"
    );

    while (true) {

        fb = esp_camera_fb_get();

        if (!fb) {
            Serial.println("Camera capture failed");
            res = ESP_FAIL;
            break;
        }

        if (fb->format != PIXFORMAT_JPEG) {
            esp_camera_fb_return(fb);
            res = ESP_FAIL;
            break;
        }

        res = httpd_resp_send_chunk(
            req,
            STREAM_BOUNDARY,
            strlen(STREAM_BOUNDARY)
        );

        if (res == ESP_OK) {

            char part_buf[64];

            size_t hlen = snprintf(
                part_buf,
                sizeof(part_buf),
                STREAM_PART,
                fb->len
            );

            res = httpd_resp_send_chunk(
                req,
                part_buf,
                hlen
            );
        }

        if (res == ESP_OK) {
            res = httpd_resp_send_chunk(
                req,
                (const char*)fb->buf,
                fb->len
            );
        }

        esp_camera_fb_return(fb);
        fb = NULL;

        if (res != ESP_OK) {
            break;
        }
    }

    return res;
}

// ==========================================
// START CAMERA WEB SERVER
// ==========================================

void startCameraServer() {

    httpd_config_t config = HTTPD_DEFAULT_CONFIG();

    config.server_port = 80;

    httpd_uri_t index_uri = {
        .uri = "/",
        .method = HTTP_GET,
        .handler = index_handler,
        .user_ctx = NULL
    };

    if (httpd_start(&camera_httpd, &config) == ESP_OK) {
        httpd_register_uri_handler(
            camera_httpd,
            &index_uri
        );
    }

    httpd_config_t stream_config = HTTPD_DEFAULT_CONFIG();

    stream_config.server_port = 81;
    stream_config.ctrl_port = 32769;

    httpd_uri_t stream_uri = {
        .uri = "/stream",
        .method = HTTP_GET,
        .handler = stream_handler,
        .user_ctx = NULL
    };

    if (httpd_start(&stream_httpd, &stream_config) == ESP_OK) {
        httpd_register_uri_handler(
            stream_httpd,
            &stream_uri
        );
    }
}

// ==========================================
// SETUP
// ==========================================

void setup() {

    Serial.begin(115200);
    Serial.setDebugOutput(false);

    Serial.println();
    Serial.println("Starting ESP32-CAM...");

    camera_config_t config;

    config.ledc_channel = LEDC_CHANNEL_0;
    config.ledc_timer = LEDC_TIMER_0;

    config.pin_d0 = Y2_GPIO_NUM;
    config.pin_d1 = Y3_GPIO_NUM;
    config.pin_d2 = Y4_GPIO_NUM;
    config.pin_d3 = Y5_GPIO_NUM;
    config.pin_d4 = Y6_GPIO_NUM;
    config.pin_d5 = Y7_GPIO_NUM;
    config.pin_d6 = Y8_GPIO_NUM;
    config.pin_d7 = Y9_GPIO_NUM;

    config.pin_xclk = XCLK_GPIO_NUM;
    config.pin_pclk = PCLK_GPIO_NUM;
    config.pin_vsync = VSYNC_GPIO_NUM;
    config.pin_href = HREF_GPIO_NUM;

    config.pin_sccb_sda = SIOD_GPIO_NUM;
    config.pin_sccb_scl = SIOC_GPIO_NUM;

    config.pin_pwdn = PWDN_GPIO_NUM;
    config.pin_reset = RESET_GPIO_NUM;

    config.xclk_freq_hz = 20000000;

    config.pixel_format = PIXFORMAT_JPEG;

    if (psramFound()) {

        config.frame_size = FRAMESIZE_VGA;
        config.jpeg_quality = 8;
        config.fb_count = 2;
        config.grab_mode = CAMERA_GRAB_LATEST;

    } else {

        config.frame_size = FRAMESIZE_VGA;
        config.jpeg_quality = 10;
        config.fb_count = 1;
        config.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
    }

    // Initialize camera
    esp_err_t err = esp_camera_init(&config);

    if (err != ESP_OK) {
        Serial.printf(
            "Camera initialization failed: 0x%x\n",
            err
        );
        return;
    }

    // Camera image settings
    sensor_t *s = esp_camera_sensor_get();

    if (s != NULL) {
        s->set_brightness(s, 1);
        s->set_contrast(s, 1);
        s->set_saturation(s, 0);
        s->set_sharpness(s, 2);
        s->set_whitebal(s, 1);
        s->set_awb_gain(s, 1);
        s->set_wb_mode(s, 0);
        s->set_exposure_ctrl(s, 1);
        s->set_gain_ctrl(s, 1);
        s->set_bpc(s, 1);
        s->set_wpc(s, 1);
        s->set_lenc(s, 1);
    }

    // Connect to Wi-Fi
    WiFi.begin(ssid, password);
    WiFi.setSleep(false);

    Serial.print("Connecting to Wi-Fi");

    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.print(".");
    }

    Serial.println();
    Serial.println("Wi-Fi connected!");

    // Start camera servers
    startCameraServer();

    Serial.println();
    Serial.println("ESP32-CAM READY!");
    Serial.print("Camera webpage: http://");
    Serial.println(WiFi.localIP());

    Serial.print("Video stream: http://");
    Serial.print(WiFi.localIP());
    Serial.println(":81/stream");
}

// ==========================================
// LOOP
// ==========================================

void loop() {

    if (WiFi.status() != WL_CONNECTED) {
        Serial.println("Wi-Fi disconnected. Reconnecting...");
        WiFi.reconnect();
    }

    delay(1000);
}
