"""Exercise the shared WebUI installer with a RAM partition and simulated sources."""
from pathlib import Path
from test_console_lifecycle import IDF, body, run_native

www = Path('components/ts_ota/src/ts_ota_www.c')
code = r'''
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include "ts_ota.h"
#include "cJSON.h"
typedef cJSON *ts_api_result_t;
#define ts_api_result_ok(r,d) (*(r)=(d))
#define ESP_ERR_INVALID_RESPONSE 0x108
#define ESP_LOGE(...) ((void)0)
#define WWW_FLASH_BUFFER_SIZE 4096
#define WWW_FLASH_ERASE_CHUNK_SIZE 65536
#define heap_caps_malloc(n,flags) malloc(n)
#define vTaskDelay(n) ((void)0)
#define ts_event_post(...) (++events)
typedef struct { size_t size; } esp_partition_t;
typedef struct { const char *base_path,*partition_label; int max_files,format_if_mount_failed; } esp_vfs_spiffs_conf_t;
typedef void *esp_http_client_handle_t;
static uint8_t source[8192], flash[sizeof source];
static const esp_partition_t part_fixture={sizeof flash};
#define esp_partition_find_first(...) (&part_fixture)
static bool mounted=true,s_www_ota_abort_requested,chunked,updating;
static bool ts_www_begin_update(void){assert(!updating);updating=true;return true;}
static void ts_www_end_update(void){assert(updating);updating=false;}
static size_t sent,events,erasures;
static ts_ota_progress_t s_www_progress;
#define outcome s_www_progress.state
#define s_www_progress_mutex 1
#define pdTRUE 1
#define pdPASS 1
#define xSemaphoreTake(a,b) pdTRUE
#define xSemaphoreGive(a) ((void)0)
#define vTaskDelete(t) ((void)0)
static struct { bool from_sdcard;char url[TS_OTA_WWW_URL_MAX_LEN+1];bool skip_cert_verify;ts_ota_progress_cb_t progress_cb;void *user_data; } s_www_config={false,"image.bin"};
static ts_ota_job_t job;
ts_ota_job_t ts_ota_job(void){return job;}
esp_err_t ts_ota_www_init(void){return ESP_OK;}
enum {OK,UNMOUNT,ERASE,WRITE,VERIFY,MOUNT,ENTRY,SHORT,LATE_ABORT};
static int fault;
static int esp_spiffs_mounted(const char *name){return mounted;}
static int esp_vfs_spiffs_unregister(const char *name){
    assert(mounted);if(fault==UNMOUNT)return ESP_FAIL;
    mounted=false;return ESP_OK;
}
static int esp_vfs_spiffs_register(const esp_vfs_spiffs_conf_t *c){
    assert(!mounted && !c->format_if_mount_failed);
    if(fault==MOUNT || fault==LATE_ABORT)return ESP_FAIL;
    mounted=true;return ESP_OK;
}
static int esp_partition_erase_range(const esp_partition_t *p,size_t off,size_t n){
    assert(updating && !mounted && off+n<=sizeof flash);++erasures;
    if(fault==LATE_ABORT)s_www_ota_abort_requested=true;
    memset(flash+off,255,n);return fault==ERASE?ESP_FAIL:ESP_OK;
}
static int esp_partition_write(const esp_partition_t *p,size_t off,const void *data,size_t n){
    assert(updating && !mounted && off+n<=sizeof flash);
    if(fault==WRITE)return ESP_FAIL;
    memcpy(flash+off,data,n);return ESP_OK;
}
static int esp_partition_read(const esp_partition_t *p,size_t off,uint8_t *data,size_t n){
    assert(updating && !mounted && off+n<=sizeof flash);
    memcpy(data,flash+off,n);if(fault==VERIFY)data[0]^=1;return ESP_OK;
}
static int mock_stat(const char *name,struct stat *out){
    if(name[0]=='/'){assert(mounted);if(fault==ENTRY)return -1;}
    return stat("image.bin",out);
}
#define stat(name,out) mock_stat(name,out)
static int open_download(void **client,size_t *len){*client=source;sent=0;*len=chunked?0:sizeof source;return ESP_OK;}
static int esp_http_client_read(void *c,char *dest,size_t n){
    if(fault==SHORT && sent)return 0;
    if(n>733)n=733;
    if(n>sizeof source-sent)n=sizeof source-sent;
    memcpy(dest,source+sent,n);sent+=n;return n;
}
#define esp_http_client_is_complete_data_received(c) (sent==sizeof source)
#define esp_http_client_cleanup(c) ((void)0)
static void check_status(bool running);
bool ts_ota_claim(ts_ota_job_t owner){assert(!job);job=owner;return true;}
void ts_ota_release(ts_ota_job_t owner){
    assert(job==owner && (outcome==TS_OTA_STATE_ERROR || outcome==TS_OTA_STATE_PENDING_REBOOT));
    check_status(false);
    job=TS_OTA_JOB_NONE;
}
static bool create_fail;
static int create_worker(void (*fn)(void*)){
    ts_ota_progress_t p;
    assert(!ts_ota_www_get_progress(&p) && p.state==TS_OTA_STATE_DOWNLOADING);
    assert(!p.received_size && !p.total_size && !p.progress_percent && !p.error);
    check_status(true);
    if(create_fail)return 0;
    fn(NULL);return pdPASS;
}
#define xTaskCreate(fn,...) create_worker(fn)
'''
for name in ('www_ota_update_progress','ts_ota_www_get_progress','remount_www','install_www',
             'www_ota_task','start_www','ts_ota_www_restore_file'):
    code += body(www,name)
code += body('components/ts_api/src/ts_api_ota.c','api_ota_www_progress')
code += r'''
static void check_status(bool running){
    cJSON *data=NULL;
    assert(!api_ota_www_progress(NULL,&data));
    assert(cJSON_IsTrue(cJSON_GetObjectItem(data,"running"))==running);
    assert(cJSON_IsTrue(cJSON_GetObjectItem(data,"can_abort"))==(outcome==TS_OTA_STATE_DOWNLOADING));
    cJSON_Delete(data);
}
int main(void){
    for(unsigned i=0;i<sizeof source;i++)source[i]=(uint8_t)(i*13);
    FILE *f=fopen("image.bin","wb");assert(f && fwrite(source,1,sizeof source,f)==sizeof source && !fclose(f));
    for(int sd=0;sd<2;sd++){
        s_www_progress=(ts_ota_progress_t){.state=TS_OTA_STATE_ERROR,.error=TS_OTA_ERR_INTERNAL,
            .total_size=8,.received_size=4,.progress_percent=50};
        create_fail=true;
        assert(start_www("image.bin",sd,false,NULL,NULL)==ESP_ERR_NO_MEM && !job && outcome==TS_OTA_STATE_ERROR);
        create_fail=false;
        assert(!start_www("image.bin",sd,false,NULL,NULL) && !job && outcome==TS_OTA_STATE_PENDING_REBOOT);
    }
    const char *names[]={NULL,"webui_unmount","webui_erase","webui_write","webui_verify","webui_mount","webui_entry","webui_transfer"};
    for(int mode=0;mode<4;mode++){
        s_www_config.from_sdcard=mode==1;
        chunked=mode==3;
        for(fault=0;fault<=(mode<2?ENTRY:SHORT);fault++){
            const char *stage=NULL;
            mounted=true;events=erasures=0;
            int rc=install_www(mode==0?source:NULL,mode==0?sizeof source:0,&stage);
            assert(!updating && mounted==(fault!=MOUNT) && erasures==(fault!=UNMOUNT));
            if(fault==OK){
                assert(!rc && outcome==TS_OTA_STATE_PENDING_REBOOT && events==1 && !memcmp(source,flash,sizeof flash));
            } else assert(rc && !events && outcome==TS_OTA_STATE_ERROR && !strcmp(stage,names[fault]));
        }
    }
    fault=OK;mounted=false;erasures=events=0;
    assert(ts_ota_www_restore_file("image.bin")==ESP_ERR_INVALID_STATE && !erasures);
    job=TS_OTA_JOB_RECOVERY;
    assert(ts_ota_www_restore_file("image.bin")==ESP_OK && mounted && !updating && events==1);
    fault=VERIFY;mounted=false;
    assert(ts_ota_www_restore_file("image.bin")!=ESP_OK && !updating && outcome==TS_OTA_STATE_ERROR);
    fault=LATE_ABORT;
    const char *stage=NULL;mounted=true;events=erasures=0;
    assert(install_www(source,sizeof source,&stage)!=ESP_OK);
    assert(!mounted && !updating && erasures==1 && !events && outcome==TS_OTA_STATE_ERROR);
    assert(!strcmp(stage,"webui_mount"));
    puts("PASS WebUI installer: browser, SD, boot recovery, HTTP, chunked, short transfer, detach/write/verify/remount errors");
}
'''
run_native(code,[IDF/'components/json/cJSON/cJSON.c'],extra_include_dirs=[Path('components/ts_ota/include'),Path('components/ts_core/ts_event/include')])
