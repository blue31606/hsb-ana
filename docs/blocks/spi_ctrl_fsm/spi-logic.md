# `spi`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`spi_ctrl_fsm`](README.md) › [`spi`](spi.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`spi`](spi.md)。

## 概要

SPI 位元組層控制器，支援 single / dual / quad（`spi_width` 0 / 1 / 2）與四種 SPI mode（CPOL / CPHA）。IDLE 收到 `start` 時鎖存這個 byte 的命令（讀 / 寫 / 是否結束、寬度、分頻 `prescaler`），拉低選定目標的 `CS_N`，SCK 停在 CPOL 電位，並先把第一筆資料放上 SDIO。CS_SETUP 固定等兩個 SCK 週期才開始時脈。之後 SEND / WAIT 兩個狀態交替翻轉 SCK（每 `prescaler + 1` 拍一次）：SEND 邊緣上把寫入資料左移、讀取時從 SDIO 取樣進 `rRdData`（每次 1 / 2 / 4 bit）；WAIT 邊緣上送出下一段寫入資料。一個 byte（`rSentCnt` 到 8）結束時：若是結束命令就拉高 CS 回 IDLE；若要求 turnaround（例如讀取前的 dummy cycle），進 TURNAROUND 空轉 `turnaround_len` 個時脈並放開 SDIO；否則立即接著下一個 byte（`cmd_ack` 通知上層），CS 保持低。讀滿一個 byte 時拉 `rd_data_valid`。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `SDIO_in`、`prescaler`、`read`、`spi_mode`、`spi_width`、`start`、`stop`、`targ_sel`、`turnaround`、`turnaround_len` …（共 12） |
| → | `其他（輸出埠）` | `CS_N`、`SCK`、`SDIO_en`、`SDIO_out`、`busy`、`cmd_ack`、`rd_data`、`rd_data_valid` |

### 原始碼

**宣告**

```systemverilog
L65   reg  [`STATE_SPI_WIDTH-1:0]      rSpiState;
L76   reg [3:0]           rSDIO;
L77   reg [3:0]           rSDIO_en;
L78   reg                 rSCK;
L79   reg [MAX_TARGET:0]  rCS_N;
L82   reg [2:0]           rCsSetupCnt;
L84   reg [3:0]                    rCycleCnt;
L85   reg [`BITS_PER_WORD-1:0]     rWrData;
L86   reg [5:0]                    rSentCnt;
L87   reg [5:0]                    rSentCntMax;
L88   reg [7:0]                    rRdData;
L90   reg rCmdAck;
L91   reg rRdDataValid;
L93   reg [4:0]                    rSpiCmd;
L94   reg [7:0]                    rTurnaroundLen;
L95   reg [1:0]                    rSpiWidth;
L96   reg [3:0]                    rPreScaler;
L97   reg [2:0]                    incr;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv)）

```systemverilog
L114  always_comb begin
L115    case (rSpiWidth)
L116      2'h0:   begin           // Single SPI
L117        incr        = 3'h1;
L118        rSentCntMax = 6'h7;
L119      end
L120      2'h1:   begin           // Dual SPI
L121        incr        = 3'h2;
L122        rSentCntMax = 6'h6;
L123      end
L124      2'h2:   begin           // Quad SPI
L125        incr        = 3'h4;
L126        rSentCntMax = 6'h4;
L127      end
L128      default:    begin
L129        incr        = 3'h1;
L130        rSentCntMax = 6'h7;
L131      end
L132    endcase
L133  end

L135  always@(posedge clk) begin
L136    if (rst) begin
L137      rSpiState       <=  STATE_SPI_IDLE ;
L138      rWrData         <=  8'h00;
L139      rRdData         <=  8'h00;
L140      rCS_N           <=  {NUM_TARGETS{1'b1}};
L141      rCmdAck         <= 1'b0;
L142      rSCK            <= 1'b0;
L143      rPreScaler      <= 4'h0;
L144      rSpiCmd         <= 5'h0;
L145      rTurnaroundLen  <= 8'h0;
L146      rSpiWidth       <= 2'h0;
L147      rRdDataValid    <= 1'b0;
L148      rCycleCnt       <= 4'h0;
L149      rSentCnt        <= 6'h0;
L150      rSDIO_en        <= 4'b0000;
L151      rSDIO           <= 4'b0000;
L152      rCsSetupCnt     <= 3'h0;
L153    end
L154    else begin
L155      case(rSpiState)
L156        STATE_SPI_IDLE: begin
L157          rPreScaler          <= prescaler;
L158          rSpiCmd             <= {write,stop, read, spi_mode};
L159          rTurnaroundLen      <= turnaround_len;
L160          rSpiWidth           <= spi_width;
L161          rRdDataValid        <= 1'b0;
L162          rRdData             <= 8'h00;
L163          rWrData             <= wr_data;
L164          rCycleCnt           <= 4'h0;
L165          rSentCnt            <= 6'h0;
L166          if (start) begin
L167            // Assert CS and hold SCK at CPOL. Insert fixed CS setup delay (2 SCK cycles) before first SCK edge.
L168            rSpiState           <= STATE_SPI_CS_SETUP;
L169            rCmdAck             <= 1'b1;
L170            if (targ_sel < NUM_TARGETS) begin
L171              rCS_N[targ_sel]     <= 1'b0;
L172            end
L173            rSCK         <= spi_mode[`CPOL];
L174            rCsSetupCnt  <= 3'h0;
L175            rSDIO_en     <= f_sdio_en(write, spi_width);
L176            rSDIO        <= (!write)            ? 4'b0000 :
L177                            (spi_width == 2'h1) ? {2'b11, wr_data[7:6]} :  // Dual Spi
L178                            (spi_width == 2'h2) ? wr_data[7:4] :           // Quad Spi
L179                                                  {3'b110, wr_data[7]};    // Single Spi
L180          end
L181          else begin
L182            rSpiState       <= STATE_SPI_IDLE;
L183            rCmdAck         <= 1'b0;
L184            rSCK            <= spi_mode[`CPOL];
L185            rCS_N           <= {NUM_TARGETS{1'b1}};
L186            rSDIO_en        <= 4'b0000;
L187            rSDIO           <= 4'b0000;
L188          end
L189        end
L190        // Fixed CS setup delay: wait 4 prescaler intervals (2 full SCK cycles) before first toggle
L191        STATE_SPI_CS_SETUP: begin
L192          rCmdAck      <= 1'b0;
L193          rRdDataValid <= 1'b0;
L194          if (rCycleCnt == rPreScaler) begin
L195            rCycleCnt    <= 4'h0;
L196            if (rCsSetupCnt == 3'h3) begin
L197              // After 4 half-cycles worth of time, move to CPHA-selected phase
L198              rSpiState <= (rSpiCmd[`CPHA]) ? STATE_SPI_WAIT : STATE_SPI_SEND;
L199            end
L200            else begin
L201              rCsSetupCnt <= rCsSetupCnt + 1'b1;
L202              rSpiState   <= STATE_SPI_CS_SETUP;
L203            end
L204          end
L205          else begin
L206            rCycleCnt <= rCycleCnt + 1'b1;
L207          end
L208        end
L209  
L210        STATE_SPI_SEND: begin
L211          rCmdAck        <= 1'b0;
L212          if (rCycleCnt == rPreScaler) begin
L213            rCycleCnt   <= 4'h0;
L214            rSpiState   <= STATE_SPI_WAIT;
L215            rSCK        <= ~rSCK;
L216            rWrData     <= rWrData << incr;
L217            rSentCnt    <= rSentCnt + incr;
L218            if (rSpiCmd[`READ]) begin
L219              if (rSpiWidth == 2'h0) begin
L220                rRdData <= {rRdData[6:0],SDIO_in[1]};
L221              end
L222              else if (rSpiWidth == 2'h1) begin
L223                rRdData <= {rRdData[5:0],SDIO_in[1:0]};
L224              end
L225              else if (rSpiWidth == 2'h2) begin
L226                rRdData <= {rRdData[3:0],SDIO_in[3:0]};
L227              end
L228              else begin
L229                rRdData <= {rRdData[6:0],SDIO_in[1]};
L230              end
L231            end
L232            rRdDataValid <= ((rSentCnt == rSentCntMax) && rSpiCmd[`READ]);
L233          end
L234          else begin
L235            rCycleCnt <= rCycleCnt + 1'b1;
L236            rSpiState <= STATE_SPI_SEND;
L237          end
L238        end
L239  
L240        STATE_SPI_WAIT: begin
L241          rRdDataValid <= 1'b0;
L242          if (rCycleCnt == rPreScaler) begin
L243            rCycleCnt   <= 4'h0;
L244            if (rSentCnt < 6'h8) begin
L245              rSCK      <= ~rSCK;
L246              rSpiState <=  STATE_SPI_SEND;
L247              rSDIO_en  <= f_sdio_en(rSpiCmd[`WRITE], rSpiWidth);          // No write
L248              rSDIO     <= (!rSpiCmd[`WRITE])  ? 4'b0000 :                // No write
L249                           (rSpiWidth == 2'h1) ? {2'b11, rWrData[7:6]} :  // Dual Spi
L250                           (rSpiWidth == 2'h2) ? rWrData[7:4] :           // Quad Spi
L251                                                 {3'b110, rWrData[7]};    // Single Spi
L252            end
L253            else if (rSpiCmd[`PAUSE]) begin
L254              rSDIO_en          <= 4'b0000;
L255              rSDIO             <= 4'b0000;
L256              rSpiState         <= STATE_SPI_IDLE;
L257              rCS_N             <= {NUM_TARGETS{1'b1}};
L258            end
L259            else if (turnaround) begin
L260              rSentCnt        <= 6'h0;
L261              rSpiCmd         <= {write, stop, read,spi_mode};
L262              rSpiState       <= STATE_SPI_TURNAROUND;
L263              rCmdAck         <= 1'b1;
L264              rSCK            <= ~rSCK;
L265              rSDIO_en        <= 4'b0000;
L266              rSDIO           <= 4'b0000;
L267            end
L268            else begin
L269              rSCK                <= ~rSCK;
L270              rSpiCmd             <= {write, stop, read,spi_mode};
L271              rTurnaroundLen      <= turnaround_len;
L272              rSpiWidth           <= spi_width;
L273              rPreScaler          <= prescaler;
L274              rSpiState           <= STATE_SPI_SEND;
L275              rCmdAck             <= 1'b1;
L276              rSDIO_en            <= f_sdio_en(write, spi_width);
L277              rSDIO               <= (!write)            ? 4'b0000 :
L278                                     (spi_width == 2'h1) ? {2'b11, wr_data[7:6]} :  // Dual Spi
L279                                     (spi_width == 2'h2) ? wr_data[7:4] :           // Quad Spi
L280                                                           {3'b110, wr_data[7]};    // Single Spi
L281              rWrData             <= wr_data;
L282              rSentCnt            <= 6'h0;
L283            end
L284          end
L285          else begin
L286            rCycleCnt <= rCycleCnt + 1'b1;
L287          end
L288        end
L289        STATE_SPI_TURNAROUND: begin
L290          rRdDataValid <= 1'b0;
L291          rCmdAck      <= 1'b0;
L292          if (rCycleCnt == rPreScaler) begin
L293            rCycleCnt   <= 4'h0;
L294            rSCK        <= ~rSCK;
L295            if (rSentCnt == ((rTurnaroundLen-1)*2)) begin   // Last SCK edge in WAIT state
L296              rSpiState   <= STATE_SPI_WAIT;
L297              rCycleCnt   <= 4'h0;
L298              rSentCnt    <= 6'h8;
L299            end
L300            else begin
L301              rSentCnt <= rSentCnt + 1'b1;
L302            end
L303          end
L304          else begin
L305            rCycleCnt <= rCycleCnt + 1'b1;
L306          end
L307        end
L308      endcase
L309    end
L310  end

L314  assign SCK = rSCK;

L315  assign SDIO_en  = rSDIO_en;

L316  assign SDIO_out = rSDIO;

L317  assign CS_N = rCS_N;

L318  assign rd_data = rRdData;

L319  assign rd_data_valid = rRdDataValid;

L320  assign cmd_ack = rCmdAck;

L321  assign busy = (rSpiState != STATE_SPI_IDLE);
```

行號連結：[L114](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L114-L133)、[L135](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L135-L310)、[L314](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L314-L314)、[L315](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L315-L315)、[L316](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L316-L316)、[L317](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L317-L317)、[L318](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L318-L318)、[L319](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L319-L319)、[L320](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L320-L320)、[L321](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/spi/spi.sv#L321-L321)

</details>
