# `m_apb_reg`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`sys_init`](../sys_init/README.md) › [`m_apb_reg`](m_apb_reg.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`m_apb_reg`](m_apb_reg.md)。

## 概要

APB 主端序列器：啟動後依序發出 `N_REG` 筆 APB 存取（位址 / 資料 / 讀寫取自 `i_addr`、`i_data`、`i_wren` 陣列）。啟動條件 `init_en`：上電後倒數 `N_DELAY` 拍自動觸發（`i_init_en` 為 0 時），或 `i_init` 上升沿手動觸發。狀態機 IDLE → SEQ_START（拉 `psel`，下一拍 `penable`，等 `pready`）→ 記下這筆的位址與讀回值（`reg_addr` / `reg_rdbk`）→ SEQ_WAIT 等 `N_DELAY` 拍 → 下一筆；最後一筆完成時回 IDLE 並拉 `o_done`。`o_err` 記錄回應中的 `pserr`。用在 `sys_init` 開機時寫一串初始暫存器。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_addr`、`i_data`、`i_init`、`i_init_en`、`i_wren` |
| → | `其他（輸出埠）` | `o_addr`、`o_data`、`o_done`、`o_err`、`o_ready` |
| → | `APB（輸出埠）` | `o_apb_m2s` |

### 原始碼

**宣告**

```systemverilog
L41   logic [7:0] init_delay;
L42   logic       init_q;
L43   logic       init_en;
L63   logic [W_DATA-1:0] reg_rdbk [N_REG];
L64   logic [W_ADDR-1:0] reg_addr [N_REG];
L65   logic [ W_CNT-1:0] reg_seq;
L66   logic [       7:0] cntr;
L67   logic              done;
L68   logic              ready;
L70   logic              psel;
L71   logic              penable;
L72   logic [W_ADDR-1:0] paddr;
L73   logic [W_DATA-1:0] pwdata;
L74   logic              pwrite;
L75   logic              pserr;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv)）

```systemverilog
L48   always_ff @(posedge i_aclk) begin
L49     if (i_arst) begin
L50       init_delay <= N_DELAY;
L51       init_q     <= 1'b0;
L52       init_en    <= 1'b0;
L53     end
L54     else begin
L55       init_q     <= i_init;
L56       init_delay <= (|init_delay) ? init_delay - 1'b1 : init_delay;
L57       init_en    <= (!i_init_en & (init_delay == 1)) | (i_init & !init_q);
L58     end
L59   end

L77   always_ff @(posedge i_aclk) begin
L78     if (i_arst) begin
L79       state    <= IDLE;
L80       reg_addr <= '{default:0};
L81       reg_rdbk <= '{default:0};
L82       reg_seq  <= 0;
L83       cntr     <= 0;
L84       done     <= 0;
L85       ready    <= 0;
L86       psel     <= 0;
L87       penable  <= 0;
L88       paddr    <= 0;
L89       pwdata   <= 0;
L90       pwrite   <= 0;
L91       pserr    <= 0;
L92     end
L93     else begin
L94       pserr    <= i_apb_s2m.pserr & i_apb_s2m.pready;
L95       case (state)
L96         IDLE: begin
L97           reg_addr  <= '{default:0};
L98           reg_rdbk  <= '{default:0};
L99           reg_seq   <= 0;
L100          cntr      <= 0;
L101          done      <= 0;
L102          ready     <= 1;
L103          psel      <= 0;
L104          penable   <= 0;
L105          pwrite    <= 0;
L106          paddr     <= 0;
L107          pwdata    <= 0;
L108          if (init_en) begin
L109            state   <= SEQ_START;
L110            done    <= 0;
L111            ready   <= 0;
L112            psel    <= 1;
L113            penable <= 0;
L114            pwrite  <= i_wren[reg_seq];
L115            paddr   <= i_addr[reg_seq];
L116            pwdata  <= i_data[reg_seq];
L117          end
L118        end
L119        SEQ_START: begin
L120          penable   <= 1;
L121          if (penable & i_apb_s2m.pready) begin
L122            reg_addr[reg_seq] <= paddr;
L123            reg_rdbk[reg_seq] <= i_apb_s2m.prdata;
L124            reg_seq           <= reg_seq + 1'b1;
L125            if (reg_seq == N_REG-1) begin
L126              state   <= IDLE;
L127              reg_seq <= 0;
L128              done    <= 1;
L129            end
L130            else begin
L131              state   <= SEQ_WAIT;
L132            end
L133            psel    <= 0;
L134            penable <= 0;
L135            pwrite  <= 0;
L136            paddr   <= 0;
L137            pwdata  <= 0;
L138            cntr    <= N_DELAY; // wait 8 cycles before next sequence
L139          end
L140        end
L141        SEQ_WAIT: begin
L142          if (|cntr) begin
L143            cntr    <= cntr - 1'b1;
L144          end
L145          if (~|cntr) begin
L146            state   <= SEQ_START;
L147            psel    <= 1'b1;
L148            pwrite  <= i_wren[reg_seq];
L149            paddr   <= i_addr[reg_seq];
L150            pwdata  <= i_data[reg_seq];
L151          end
L152        end
L153        default: state <= IDLE;
L154      endcase
L155    end
L156  end

L158  assign o_done            = done;

L159  assign o_data            = reg_rdbk;

L160  assign o_addr            = reg_addr;

L161  assign o_ready           = ready;

L162  assign o_err             = pserr;

L163  assign o_apb_m2s.psel    = psel;

L164  assign o_apb_m2s.penable = penable;

L165  assign o_apb_m2s.paddr   = paddr;

L166  assign o_apb_m2s.pwdata  = pwdata;

L167  assign o_apb_m2s.pwrite  = pwrite;
```

行號連結：[L48](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv#L48-L59)、[L77](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv#L77-L156)、[L158](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv#L158-L158)、[L159](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv#L159-L159)、[L160](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv#L160-L160)、[L161](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv#L161-L161)、[L162](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv#L162-L162)、[L163](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv#L163-L163)、[L164](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv#L164-L164)、[L165](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv#L165-L165)、[L166](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv#L166-L166)、[L167](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/m_apb_reg.sv#L167-L167)

</details>
