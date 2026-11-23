// STM32 status and the receipt for the current selection confirm the displayed mode.
const fmt = require("../../utils/fmt.js");
const COLLECTION="commands", STORAGE_KEY="lastDeviceId", DEFAULT_DEVICE_ID="esp32-dev01";
const CMDS = [
  { cmd: "arm", label: "ARM", desc: "准备参与电机", cls: "info" },
  { cmd: "start", label: "START", desc: "拍照成功后执行一次", cls: "ok" },
  { cmd: "stop", label: "STOP", desc: "取消拍照或停止运动", cls: "warn" },
  { cmd: "reset", label: "RESET", desc: "停止并清理会话", cls: "danger" },
];

/** 命令英文名 → 中文展示名 */
const CMD_LABEL = {
  arm: "ARM（待命）",
  start: "START（开始）",
  stop: "STOP（停止）",
  reset: "RESET（复位）",
  // 模式命令：云端 cmd 是 mode_press / mode_rub / mode_slide（只选模式，不启动）
  mode_press: "选择模式：按压",
  mode_rub: "选择模式：揉搓",
  mode_slide: "选择模式：滑动",
};

/**
 * 3 种运动模式（顺序即展示顺序）
 * · key  : "press" | "rub" | "slide"，仅用于页面内部标识
 * · cmd  : 下发给云函数的 cmd（白名单内的 mode_* 字符串）
 * · name : 中文名
 * · en   : 英文后缀，展示成「按压 PRESS」
 * · act  : 该模式对应的 STM32 动作（说明文字用）
 * · cls  : 配色类名，复用本页既有 cmd-info / cmd-ok / cmd-warn 三色
 */
const MODES = [
  { key: "press", cmd: "mode_press", name: "按压", en: "PRESS", act: "Z 轴下压并回位", cls: "info" },
  { key: "rub", cmd: "mode_rub", name: "揉搓", en: "RUB", act: "Z + Yaw 往复", cls: "ok" },
  { key: "slide", cmd: "mode_slide", name: "滑动", en: "SLIDE", act: "Z + X 平移", cls: "warn" },
];

/** 模式区说明文案（保证与 ESP32 / STM32 端定义一致，改动作前先同步文档） */
const MODE_NOTE_ROWS = [
  { name: "按压", desc: "Z 轴下压再回位" },
  { name: "揉搓", desc: "Z + Yaw 往复运动" },
  { name: "滑动", desc: "Z + X 方向平移" },
];
const MODE_NOTE_FOOT = "用法：先选模式（只选中，不启动），再 ARM，待探头停稳、准备完成后点 START：开补光 → 等曝光稳定 → 采集一次 → 关补光 → 电机动作。采集失败不启动电机。命令 60 秒内有效。";

function modeFields(mode) {
 return {currentModeCmd:mode ? mode.cmd : "",currentModeText:mode ? mode.name : "未知",
  modeHintText:mode ? "STM32 已确认模式："+mode.name : "尚未取得 STM32 确认的模式"};
}

const STATE_TEXT={pending:"待发送",sent:"已下发，等待确认",accepted:"STM32 已接受",done:"已完成",failed:"失败",cancelled:"已取消",unknown:"结果未知",expired:"已过期"};
const MOTOR_STATES=["空闲","准备完成，可 START","动作运行中","动作完成","故障","正在准备电机","正在停止","图像采集中，电机等待"];
const STAGES=["无","Z 压入","Yaw 揉搓","Yaw 回中","X 滑动","Z 返回","X 返回","动作结束","确认探头停稳","补光与曝光稳定","等待图像采集完成","补光已关闭"];
const RESULTS={ok:"已完成",accepted:"STM32 已接受，等待完成",busy:"设备忙",invalid:"参数非法",not_ready:"准备未完成或视觉硬件尚未配置",fault:"电机或通信故障",capture_failed:"图像采集失败，电机未启动",capture_timeout:"图像采集超时，电机未启动",not_stationary:"探头尚未停稳，电机未启动",light_failed:"补光控制失败，电机未启动",cancelled:"已取消",timeout:"确认超时，执行结果未知",offline:"STM32 离线",unknown:"未知命令",expired:"已过期"};
Page({
 data:{deviceId:"",devicePlaceholder:DEFAULT_DEVICE_ID,cmds:CMDS,sendingCmd:"",modes:MODES,
  modeNoteRows:MODE_NOTE_ROWS,modeNoteFoot:MODE_NOTE_FOOT,currentModeCmd:"",currentModeText:"未知",
  modeHintText:"等待 STM32 状态",list:[],loading:false,inited:false,errMsg:"",envId:"",serverTimeText:"",hintText:"",
  gatewayText:"等待上报",motorConnectionText:"待确认",motorAlive:false,motorState:-1,motorStateText:"未知",motorStageText:"无",faultText:"",statusTimeText:""},
 _reqSeq:0,_statusSeq:0,_sendSeq:0,_visible:false,
 onLoad(){const app=getApp();let saved="";try{saved=wx.getStorageSync(STORAGE_KEY)||"";}catch(e){}
  this.setData({deviceId:String(saved||DEFAULT_DEVICE_ID),envId:(app.globalData&&app.globalData.env)||""});},
 onShow(){this._visible=true;this.watchCommands();this.refresh();this._timer=setInterval(()=>{if(!this.data.loading)this.refresh();},2000);},
 onHide(){this._visible=false;this.resetSelection();this.closeCommandWatch();clearInterval(this._timer);this._reqSeq++;this._statusSeq++;this.setData({loading:false});},
 onUnload(){this.onHide();clearTimeout(this._debounceTimer);},
 onPullDownRefresh(){this.refresh();},
 closeCommandWatch(){
  if(this._commandWatch){this._commandWatch.close();this._commandWatch=null;}
 },
 watchCommands(){
  this.closeCommandWatch();
  const deviceId=this.data.deviceId;
  if(!deviceId||!this._visible)return;
  try{
   this._commandWatch=wx.cloud.database().collection(COLLECTION).where({deviceId}).orderBy("createdAt","desc").limit(10).watch({
    onChange:snapshot=>{
     if(!this._visible||deviceId!==this.data.deviceId)return;
     ++this._reqSeq;
     this.showCommands(snapshot.docs);
    },
    onError:()=>{if(deviceId===this.data.deviceId)this._commandWatch=null;}
   });
  }catch(e){this._commandWatch=null;}
 },
 refresh(){if(!this._commandWatch)this.loadCommands();this.loadStatus();},
 onDeviceInput(e){this.resetSelection();this.closeCommandWatch();const value=(e.detail.value||"").trim();this.setData({deviceId:value,gatewayText:"等待上报",motorConnectionText:"待确认",statusTimeText:"",motorAlive:false,currentModeCmd:"",currentModeText:"未知"});
  this._reqSeq++;this._statusSeq++;clearTimeout(this._debounceTimer);this._debounceTimer=setTimeout(()=>this.commitDeviceId(value),500);},
 onDeviceConfirm(e){clearTimeout(this._debounceTimer);this.commitDeviceId((e.detail.value||this.data.deviceId||"").trim());},
 commitDeviceId(id){if(id!==this.data.deviceId)this.resetSelection();this.setData({deviceId:id});this.watchCommands();try{wx.setStorageSync(STORAGE_KEY,id);}catch(e){}this.refresh();},
 resetSelection(){
  ++this._sendSeq;
  this._pendingMode=null;
  this._receiptMode=null;
  this._statusTime=0;
  this._commandRows=[];
  this.setData({sendingCmd:""});
 },
 showCommands(rows){
  this._commandRows=rows;
  this.setData({list:rows.map(item=>this.formatItem(item)),loading:false,inited:true,errMsg:"",
   hintText:"暂无命令记录",serverTimeText:fmt.formatTime(new Date(),true)});
  this.applyModeReceipt();
 },
 applyModeReceipt(){
  const pending=this._pendingMode;
  if(!pending || !pending.id)return;
  const row=(this._commandRows||[]).find(item=>item._id===pending.id && item.cmd===pending.mode.cmd);
  if(!row || ["pending","sent","accepted"].includes(row.state))return;
  this._pendingMode=null;
  if(row.state!=="done" || row.result!=="ok" || !this.data.motorAlive)return;
  const done=fmt.toDate(row.doneAt);
  if(!done || this._statusTime>done.getTime())return;
  this._receiptMode={mode:pending.mode,time:done.getTime()};
  this.setData(modeFields(pending.mode));
 },
 /**
  * @brief 加载当前设备的 STM32 状态，并忽略已失效的异步响应。
  */
 loadStatus(){const deviceId=this.data.deviceId,seq=++this._statusSeq;
  if(!deviceId)return;
  return wx.cloud.callFunction({name:"sendCommand",data:{deviceId,action:"status"}}).then(res=>{
   if(!this._visible || seq!==this._statusSeq)return;
   const result=res.result||{};if(!result.ok)throw new Error(result.message||"状态查询失败");
   const st=result.status,alive=!!(st&&st.alive);
   const updated=st&&fmt.toDate(st.updatedAt);
   this._statusTime=updated ? updated.getTime() : 0;
   if(!alive || (this._receiptMode && this._statusTime>=this._receiptMode.time))this._receiptMode=null;
   const mode=alive && (this._receiptMode ? this._receiptMode.mode : MODES[st.mode]);
   const age=updated?Date.now()-updated.getTime():NaN;
   const gatewayOnline=alive||(age>=0&&age<15000);
   const gatewayText=gatewayOnline?"在线":age>=15000?"离线（上报超时）":"等待上报";
   this.setData({gatewayText,motorConnectionText:alive?"在线":gatewayOnline?"离线":"待确认",
    motorAlive:alive,motorState:st?st.state:-1,motorStateText:alive?(MOTOR_STATES[st.state]||"未知"):"未知",
    motorStageText:alive?(STAGES[st.stage]||"未知"):"无",faultText:alive&&st.fault?"故障轴："+["X","Z","Yaw"].filter((n,i)=>st.fault&(1<<i)).join("、"):"",
    statusTimeText:st?fmt.formatTime(st.updatedAt,true):"",...modeFields(mode)});
  }).catch(()=>{if(this._visible&&seq===this._statusSeq)this.setData({gatewayText:"查询失败",motorConnectionText:"待确认",motorAlive:false,currentModeCmd:"",currentModeText:"未知"});});
 },
 loadCommands(){const deviceId=this.data.deviceId,seq=++this._reqSeq;
  if(!deviceId){this.setData({list:[],loading:false});wx.stopPullDownRefresh();return Promise.resolve();}
  this.setData({loading:true,errMsg:""});
  return wx.cloud.database().collection(COLLECTION).where({deviceId}).orderBy("createdAt","desc").limit(10).get().then(res=>{
   if(!this._visible||seq!==this._reqSeq)return;
   this.showCommands(res.data||[]);
  }).catch(e=>{if(this._visible&&seq===this._reqSeq)this.setData({errMsg:e.errMsg||e.message||"读取失败"});})
  .then(()=>{if(seq===this._reqSeq){this.setData({loading:false});wx.stopPullDownRefresh();}});
 },
 formatItem(item){const state=item.state||"pending",cmd=item.cmd||"";return {_id:item._id,idText:String(item._id||"").slice(-6),
  cmdLabel:CMD_LABEL[cmd]||cmd,stateText:STATE_TEXT[state]||state,stateClass:"st-"+state,isMode:cmd.indexOf("mode_")===0,
  timeText:fmt.formatTime(item.createdAt,true),auxText:RESULTS[item.result]|| (state==="pending"?"等待设备接收；60 秒内有效":state==="sent"?"等待 STM32 回执":"")};},
 onModeTap(e){this.onSendCommand(e);},
 /**
  * @brief 根据设备状态提交普通控制命令；停止等紧急命令可优先提交。
  * @param e 包含命令 dataset 的小程序点击事件。
  */
 onSendCommand(e){const cmd=e.currentTarget.dataset.cmd;if(!cmd)return;
  const urgent=cmd==="stop"||cmd==="reset";
  if(this.data.sendingCmd&&!urgent)return;
  const deviceId=this.data.deviceId;if(!deviceId){wx.showToast({title:"请填写设备号",icon:"none"});return;}
  if(!urgent&&!this.data.motorAlive){wx.showToast({title:"等待 STM32 在线",icon:"none"});return;}
  if(!urgent&&this.data.motorState===7){wx.showToast({title:"图像采集中，请等待",icon:"none"});return;}
  if(cmd==="arm"&&!this.data.currentModeCmd){wx.showToast({title:"先选择模式并等待确认",icon:"none"});return;}
  if(cmd==="start"&&this.data.motorState!==1){wx.showToast({title:"先 ARM，等待准备完成",icon:"none"});return;}
  const mode=MODES.find(item=>item.cmd===cmd);
  if(mode)this._pendingMode={mode,id:null};
  const seq=++this._sendSeq;this.setData({sendingCmd:cmd});
  const timer=setTimeout(()=>{if(this._visible&&seq===this._sendSeq){this.setData({sendingCmd:""});wx.showToast({title:"请求结果未知，请刷新确认",icon:"none"});}},10000);
  wx.cloud.callFunction({name:"sendCommand",data:{deviceId,cmd}}).then(res=>{
   if(!this._visible||seq!==this._sendSeq)return;
   const r=res.result||{};if(!r.ok)throw new Error(r.message||"下发失败");
   if(mode && this._pendingMode){
    this._pendingMode.id=r.id;
    this.applyModeReceipt(); // The subscription can deliver before the send call returns.
   }
   if(!mode || this._pendingMode)wx.showToast({title:"命令已入队，等待 STM32 确认",icon:"none"});
   if(!this._commandWatch)this.loadCommands();
  }).catch(e=>{if(this._visible&&seq===this._sendSeq)wx.showToast({title:e.message||e.errMsg||"下发失败",icon:"none"});})
  .then(()=>{clearTimeout(timer);if(seq===this._sendSeq)this.setData({sendingCmd:""});});
 },
 openVision(){wx.navigateTo({url:"/pages/vision/vision?deviceId="+encodeURIComponent(this.data.deviceId)});},
 openTactile(){wx.navigateTo({url:"/pages/tactile/tactile?deviceId="+encodeURIComponent(this.data.deviceId)});},
 openTelemetry(){wx.navigateTo({url:"/pages/telemetry/telemetry?deviceId="+encodeURIComponent(this.data.deviceId)});},
 onRetry(){this.refresh();}
});
