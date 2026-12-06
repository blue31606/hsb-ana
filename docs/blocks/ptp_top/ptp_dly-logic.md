# `ptp_dly`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`ptp_top`](README.md) › [`ptp_dly`](ptp_dly.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`ptp_dly`](ptp_dly.md)。

## 概要

負責送出量測路徑延遲用的 PTP 訊息，並收集時間戳。觸發：gPTP / 1588 P2P 模式下每個 PPS 送一次 Pdelay_Req（`pdly_req_tx`），E2E 模式則由 `ptp_sync` 的 `i_dly_req`（收到 Sync 之後）觸發 Delay_Req。收到對方的 Pdelay_Req 時記下它的收到時間、序號與來源 port（`pdly_req_rx`），準備回 Pdelay_Resp。狀態機 WAIT_FOR_PDLY_REQ_EN 依情況設定要送的訊息（型別、長度 44 / 54 byte、目的 MAC：P2P 用不轉發的多播位址）→ TX_PDLY_REQ 送出 → WAIT_FOR_TX_PDLY_REQ_STAMP 等 MAC 回報送出時間戳：送 Pdelay_Resp 之後，用這個時間戳再送一個 Pdelay_Resp_Follow_Up（two-step）；送 Pdelay_Req / Delay_Req 時則記下 t1。訊息欄位跨到 host 時脈（`u_ptp_egress_data_cdc`）後組成 `ptp_tx_data`（L2 header + PTP 共用 header + 時間戳 + requestingPortIdentity，clockIdentity 由 MAC 插入 `FFFE` 產生），以 `o_ptp_tx_vld` 通知送出。回應訊息到達時以 `is_src_resp_match`（序號、port、clock ID 都相符）過濾，再輸出 t1–t4 與 correctionField（`o_dly_*`）給 `ptp_calc`。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_ptp_egress_data_cdc` | `controlField_sync`、`eth_mac_addr_sync`、`logMessageInterval_sync`、`majorSdoId_sync`、`messageLength_sync`、`msg_type_sync`、`pdly_req_tx_vld_sync`、`ptp_domain_sync`、`req_src_portid_sync`、`sequenceId_sync` …（共 12） |
| ← | `其他（輸入埠）` | `i_cf_ns`、`i_dev_mac_addr`、`i_dly_req`、`i_dly_resp_msg_vld`、`i_is_1588_p2p`、`i_nano_sec`、`i_pdly_req_msg_vld`、`i_pdly_resp_follow_up_msg_vld`、`i_pdly_resp_msg_vld`、`i_pps` …（共 19） |
| → | `u_ptp_egress_data_cdc` | `controlField`、`eth_mac_addr`、`logMessageInterval`、`messageLength`、`msg_type`、`pdly_req_tx_vld`、`ptp_tx_len`、`req_src_portid`、`sequenceId`、`timestamp` …（共 11） |
| → | `其他（輸出埠）` | `o_dly_cf_ns`、`o_dly_follow_up_cf_ns`、`o_dly_ld`、`o_dly_t1_ts`、`o_dly_t2_ts`、`o_dly_t3_ts`、`o_dly_t4_ts`、`o_ptp_tx_data`、`o_ptp_tx_vld` |

### 原始碼

**宣告**

```systemverilog
L68   logic [PTP_TX_WIDTH-1:0] ptp_tx_len;
L69   logic [PTP_TX_WIDTH-1:0] ptp_tx_len_sync;
L74   logic      [ETH_L2_HDR_WIDTH-1:0]   eth_l2_header;
L75   logic      [PTP_EGRESS_WIDTH-1:0]   eth_tx_data;
L76   logic      [PTP_EGRESS_WIDTH-1:0]   eth_tx_data_be;
L78   logic      [47:0]                   eth_mac_addr;
L79   logic      [47:0]                   eth_mac_addr_sync;
L86   logic [PTP_EGRESS_WIDTH-ETH_L2_HDR_WIDTH-1:0] ptp_tx_data;
L88   logic        pdly_req_tx_vld;
L89   logic        pdly_req_tx_vld_sync;
L90   logic        pdly_req_tx_vld_sync_ff0;
L91   logic        pdly_req_tx_vld_sync_ff1;
L92   logic        pdly_req_tx_vld_sync_posedge;
L93   logic [15:0] pdly_req_tx_seqId;
L109  logic [3:0]  msg_type;
L110  logic        majorSdoId;
L111  logic [7:0]  minorSdoId;
L112  logic [3:0]  versionPTP;
L113  logic [15:0] messageLength;
L114  logic [7:0]  domainNumber;
L115  logic        twoStep;
L116  logic [15:0] flagField;
L117  logic [63:0] correctionField;
L118  logic [63:0] clockIdentity;
L119  logic [15:0] sourcePortID;
L120  logic [15:0] sequenceId;
L121  logic [7:0]  controlField;
L122  logic [7:0]  logMessageInterval;
L123  logic [79:0] timestamp;
L124  logic [79:0] req_src_portid;
L126  logic        majorSdoId_sync;
L127  logic        twoStep_sync;
L128  logic [3:0]  msg_type_sync;
L129  logic [15:0] messageLength_sync;
L130  logic [15:0] sequenceId_sync;
L131  logic [7:0]  controlField_sync;
L132  logic [7:0]  logMessageInterval_sync;
L133  logic [79:0] timestamp_sync;
L134  logic [79:0] req_src_portid_sync;
L135  logic [7:0]  ptp_domain_sync;
L207  logic [79:0] pdly_t1_ts;
L208  logic [79:0] pdly_t2_ts;
L209  logic [79:0] pdly_t3_ts;
L210  logic [79:0] pdly_t4_ts;
L211  logic [47:0] dly_cf_ns;
L212  logic [47:0] dly_follow_up_cf_ns;
L213  logic        pdly_ts_ld;
L214  logic [79:0] pdly_req_rx_ts;
L215  logic [15:0] pdly_req_rx_seqId;
L216  logic [79:0] pdly_req_rx_src_portid;
L217  logic        pdly_req_rx;
L218  logic        pdly_req_tx;
L219  logic        dly_req_tx;
L220  logic        dly_req_tx_ff;
L221  logic        dly_req_tx_posedge;
L222  logic        is_src_resp_match;
L223  logic        first_dly_req_tx;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv)）

```systemverilog
L81   assign eth_l2_header = {eth_mac_addr_sync, i_dev_mac_addr, PTP_ETH_TYPE};

L137  assign majorSdoId         = i_is_gPTP ? 1'h1 : 1'h0;

L138  assign versionPTP         = 4'h2;

L139  assign domainNumber       = ptp_domain_sync;

L140  assign minorSdoId         = 8'h0;

L141  assign flagField          = {6'd0, twoStep_sync, 9'd0};

L142  assign correctionField    = 64'h0;

L143  assign clockIdentity      = {i_dev_mac_addr[47:24], 16'hFFFE, i_dev_mac_addr[23:0]};

L144  assign sourcePortID       = 16'd1;

L146  assign ptp_tx_data = {
L147    // Bytes 53-50
L148    3'h0, majorSdoId_sync, msg_type_sync, 4'h1, versionPTP, messageLength_sync,
L149    // Bytes 49-46
L150    domainNumber, minorSdoId, flagField,
L151    // Bytes 45-48
L152    correctionField,
L153    // Bytes 37-34
L154    32'd0,
L155    // Bytes 33-24
L156    clockIdentity, sourcePortID,
L157    // Bytes 23-20
L158    sequenceId_sync, controlField_sync, logMessageInterval_sync,
L159    // Bytes 19-10
L160    timestamp_sync,
L161    // Bytes 9-0
L162    req_src_portid_sync
L163  };

L180  always_ff @(posedge i_hif_clk) begin
L181    if (i_hif_rst) begin
L182      pdly_req_tx_vld_sync_ff0 <= 1'b0;
L183      pdly_req_tx_vld_sync_ff1 <= 1'b0;
L184    end
L185    else begin
L186      pdly_req_tx_vld_sync_ff0 <= pdly_req_tx_vld_sync;
L187      pdly_req_tx_vld_sync_ff1 <= pdly_req_tx_vld_sync_ff0;
L188    end
L189  end

L190  assign pdly_req_tx_vld_sync_posedge = ~pdly_req_tx_vld_sync_ff1 & pdly_req_tx_vld_sync_ff0;

L192  assign eth_tx_data = {eth_l2_header, ptp_tx_data};

L196      assign eth_tx_data_be[j*8+:8] = eth_tx_data[(PTP_EGRESS_WIDTH/8-1-j)*8+:8];

L200  assign o_ptp_tx_data = eth_tx_data_be;

L201  assign o_ptp_tx_vld  = pdly_req_tx_vld_sync_posedge;

L225  assign is_src_resp_match = (pdly_req_tx_seqId==i_seq_id) && (sourcePortID==i_req_src_portid) && (clockIdentity==i_req_src_portidentity);

L227  always_ff @(posedge i_pclk) begin
L228    if (i_prst) begin
L229      pdly_req_tx <= '0;
L230    end
L231    else begin
L232      if (i_pps && (i_is_gPTP||i_is_1588_p2p)) begin
L233        pdly_req_tx <= 1'b1;
L234      end
L235      else if (pdly_req_tx && msg_type == MSG_PEER_DELAY_REQ) begin
L236        pdly_req_tx <= 1'b0;
L237      end
L238    end
L239  end

L241  assign dly_req_tx = (i_is_gPTP||i_is_1588_p2p) ? pdly_req_tx : i_dly_req;

L242  assign dly_req_tx_posedge = dly_req_tx && !dly_req_tx_ff;

L245  always_ff @(posedge i_pclk) begin
L246    if (i_prst) begin
L247      dly_req_tx_ff     <= 1'b0;
L248      pdly_req_tx_seqId <= 1'b0;
L249      first_dly_req_tx  <= 1'b0;
L250    end
L251    else begin
L252      dly_req_tx_ff <= dly_req_tx;
L253  
L254      if (dly_req_tx) begin
L255        first_dly_req_tx <= 1'b1;
L256      end
L257  
L258      if (dly_req_tx_posedge && first_dly_req_tx) begin
L259        pdly_req_tx_seqId <= pdly_req_tx_seqId + 1'b1;
L260      end
L261    end
L262  end

L264  always_ff @(posedge i_pclk) begin
L265    if (i_prst) begin
L266      pdly_req_rx_ts         <= '0;
L267      pdly_req_rx_seqId      <= '0;
L268      pdly_req_rx_src_portid <= '0;
L269      pdly_req_rx            <= 1'b0;
L270    end
L271    else begin
L272      if (i_pdly_req_msg_vld && (i_is_gPTP||i_is_1588_p2p)) begin
L273        pdly_req_rx_ts         <= {i_sec, i_nano_sec};
L274        pdly_req_rx_seqId      <= i_seq_id;
L275        pdly_req_rx_src_portid <= {i_src_clkid, i_src_portid};
L276        pdly_req_rx            <= 1'b1;
L277      end
L278      else if (pdly_req_rx && msg_type == MSG_PEER_DELAY_RESP) begin
L279        pdly_req_rx            <= 1'b0;
L280      end
L281    end
L282  end

L284  always_ff @(posedge i_pclk) begin
L285    if (i_prst) begin
L286      pdly_req_tx_vld     <= 1'b0;
L287      pdly_t1_ts          <= '0;
L288      eth_mac_addr        <= '0;
L289      msg_type            <= '0;
L290      messageLength       <= '0;
L291      timestamp           <= '0;
L292      twoStep             <= 1'b0;
L293      sequenceId          <= '0;
L294      req_src_portid      <= '0;
L295      logMessageInterval  <= '0;
L296      ptp_tx_len          <= '0;
L297      pdly_req_state      <= WAIT_FOR_PDLY_REQ_EN;
L298      controlField        <= '0;
L299    end
L300    else begin
L301    case (pdly_req_state)
L302      WAIT_FOR_PDLY_REQ_EN: begin
L303        pdly_req_tx_vld    <= 1'b0;
L304        timestamp          <= '0;
L305        twoStep            <= 1'b0;
L306        req_src_portid     <= '0;
L307        logMessageInterval <= 8'h7F;
L308        msg_type           <= '0;
L309        if (i_is_gPTP || i_is_1588_p2p) begin
L310          eth_mac_addr       <= PTP_NON_FW_MULTI_ADDR;
L311        end
L312        else begin
L313          eth_mac_addr       <= PTP_FW_MULTI_ADDR;
L314        end
L315        if (i_is_gPTP || i_is_1588_p2p) begin
L316          controlField       <= 8'h05;
L317          messageLength      <= 8'd54;
L318          ptp_tx_len         <= 'd68;
L319        end
L320        else begin
L321          controlField       <= 8'h01;
L322          messageLength      <= 8'd44;
L323          ptp_tx_len         <= 'd60;
L324        end
L325        if (dly_req_tx_ff) begin
L326          sequenceId     <= pdly_req_tx_seqId;
L327          if (i_is_gPTP || i_is_1588_p2p) begin
L328            logMessageInterval <= 8'h00;
L329            msg_type           <= MSG_PEER_DELAY_REQ;
L330          end
L331          else begin
L332            msg_type           <= MSG_DELAY_REQ;
L333          end
L334          pdly_req_state <= TX_PDLY_REQ;
L335        end
L336        else if (pdly_req_rx) begin
L337          sequenceId     <= pdly_req_rx_seqId;
L338          twoStep        <= 1'b1;
L339          timestamp      <= pdly_req_rx_ts;
L340          req_src_portid <= pdly_req_rx_src_portid;
L341          msg_type       <= MSG_PEER_DELAY_RESP;
L342          pdly_req_state <= TX_PDLY_REQ;
L343        end
L344      end
L345      TX_PDLY_REQ: begin
L346        pdly_req_tx_vld  <= 1'b1;
L347        pdly_req_state   <= WAIT_FOR_TX_PDLY_REQ_STAMP;
L348      end
L349      WAIT_FOR_TX_PDLY_REQ_STAMP: begin
L350        pdly_req_tx_vld <= 1'b0;
L351        if (i_tx_ts_vld) begin
L352          msg_type         <= 'd0;
L353          if ((i_is_gPTP || i_is_1588_p2p) && msg_type == MSG_PEER_DELAY_RESP) begin
L354            timestamp      <= {i_sec, i_nano_sec};
L355            twoStep        <= 1'b0;
L356            msg_type       <= MSG_PEER_DELAY_RESP_FOLLOW_UP;
L357            pdly_req_state <= TX_PDLY_REQ;
L358          end
L359          else if ((i_is_gPTP || i_is_1588_p2p) && msg_type == MSG_PEER_DELAY_RESP_FOLLOW_UP) begin
L360            pdly_req_state <= WAIT_FOR_PDLY_REQ_EN;
L361          end
L362          else begin
L363            pdly_t1_ts     <= {i_sec, i_nano_sec};
L364            pdly_req_state <= WAIT_FOR_PDLY_REQ_EN;
L365          end
L366        end else if (dly_req_tx && msg_type == MSG_DELAY_REQ) begin
L367          msg_type         <= 'd0;
L368          pdly_req_state   <= WAIT_FOR_PDLY_REQ_EN;
L369        end else if (i_pdly_req_msg_vld && (msg_type==MSG_PEER_DELAY_RESP || msg_type==MSG_PEER_DELAY_RESP_FOLLOW_UP)) begin
L370          msg_type         <= 'd0;
L371          pdly_req_state   <= WAIT_FOR_PDLY_REQ_EN;
L372        end
L373      end
L374      default: begin
L375        pdly_req_state <= WAIT_FOR_PDLY_REQ_EN;
L376      end
L377      endcase
L378    end
L379  end

L381  always_ff @(posedge i_pclk) begin
L382    if (i_prst) begin
L383      pdly_resp_state   <= WAIT_FOR_PDLY_RESP;
L384      dly_cf_ns         <= '0;
L385      dly_follow_up_cf_ns <= '0;
L386      pdly_t2_ts        <= '0;
L387      pdly_t3_ts        <= '0;
L388      pdly_t4_ts        <= '0;
L389      pdly_ts_ld        <= 1'b0;
L390    end
L391    else begin
L392      case (pdly_resp_state)
L393        WAIT_FOR_PDLY_RESP: begin
L394          pdly_ts_ld <= 1'b0;
L395          if (dly_req_tx_posedge) begin
L396            pdly_resp_state <= WAIT_FOR_PDLY_RESP;
L397          end
L398          else if (i_dly_resp_msg_vld || i_pdly_resp_msg_vld) begin
L399            if (is_src_resp_match) begin
L400              pdly_t2_ts     <= i_timestamp;
L401              dly_cf_ns      <= i_cf_ns;
L402              if (i_two_step) begin
L403                pdly_t4_ts      <= {i_sec, i_nano_sec};
L404                pdly_resp_state <= WAIT_FOR_PDLY_RESP_FOLLOW_UP;
L405              end
L406              else begin
L407                pdly_ts_ld        <= 1'b1;
L408                pdly_resp_state   <= WAIT_FOR_PDLY_RESP;
L409              end
L410            end
L411          end
L412        end
L413        WAIT_FOR_PDLY_RESP_FOLLOW_UP: begin
L414          if (dly_req_tx_posedge) begin
L415            pdly_resp_state <= WAIT_FOR_PDLY_RESP;
L416          end
L417          else if (i_pdly_resp_follow_up_msg_vld) begin
L418            if (is_src_resp_match) begin
L419              dly_follow_up_cf_ns <= i_cf_ns;
L420              pdly_ts_ld        <= 1'b1;
L421              pdly_t3_ts        <= i_timestamp;
L422              pdly_resp_state   <= WAIT_FOR_PDLY_RESP;
L423            end
L424          end
L425        end
L426      endcase
L427    end
L428  end

L430  assign o_dly_t1_ts  = pdly_t1_ts;

L431  assign o_dly_t2_ts  = pdly_t2_ts;

L432  assign o_dly_t3_ts  = pdly_t3_ts;

L433  assign o_dly_t4_ts  = pdly_t4_ts;

L434  assign o_dly_cf_ns  = dly_cf_ns;
```

（只列前 300 行，其餘見原始檔。）

行號連結：[L81](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L81-L81)、[L137](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L137-L137)、[L138](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L138-L138)、[L139](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L139-L139)、[L140](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L140-L140)、[L141](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L141-L141)、[L142](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L142-L142)、[L143](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L143-L143)、[L144](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L144-L144)、[L146](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L146-L163)、[L180](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L180-L189)、[L190](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L190-L190)、[L192](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L192-L192)、[L196](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L196-L196)、[L200](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L200-L200)、[L201](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L201-L201)、[L225](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L225-L225)、[L227](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L227-L239)、[L241](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L241-L241)、[L242](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L242-L242)、[L245](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L245-L262)、[L264](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L264-L282)、[L284](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L284-L379)、[L381](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L381-L428)、[L430](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L430-L430)、[L431](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L431-L431)、[L432](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L432-L432)、[L433](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L433-L433)、[L434](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/ptp/ptp_dly.sv#L434-L434)

</details>
