# `sc_fifo`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`rx_parser`](../rx_parser/README.md) › [`sc_fifo`](sc_fifo.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`sc_fifo`](sc_fifo.md)。

## 概要

單時脈 FIFO：`wr_en = wr & ~full` 時寫 `mem[wr_ptr]`、指標前進；`rd_en = rd & ~empty` 時讀出 `dout`，下一拍 `dval`。`count` 是目前筆數；`full` / `empty` / `afull` / `aempty` 都是暫存器輸出，由「下一拍的筆數」加上這拍是否還在讀寫算出，不會有組合路徑。依參數選擇記憶體樣式（LUT / block RAM / 一般）與同步或非同步 reset。`over` / `under` 標出滿時寫、空時讀的錯誤請求。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `din` |
| → | `其他（輸出埠）` | `aempty`、`afull`、`count`、`dout`、`dval`、`empty`、`full` |

### 原始碼

**宣告**

```systemverilog
L45   logic [DATA_WIDTH-1:0] mem     [BUF_DEPTH];
L52   logic [ADDR_WIDTH-1:0] wr_bin;
L53   logic [ADDR_WIDTH-1:0] wr_bin_nxt;
L54   logic                  wr_en;
L56   logic [ADDR_WIDTH-1:0] rd_bin;
L57   logic [ADDR_WIDTH-1:0] rd_bin_nxt;
L58   logic                  rd_en;
L118  logic [ADDR_WIDTH-1:0] count_nxt;
L165  logic [ADDR_WIDTH-2:0] wr_ptr;
L166  logic [ADDR_WIDTH-2:0] rd_ptr;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv)）

```systemverilog
L68     always @ (posedge clk) begin
L69       if (rst) begin
L70         wr_bin  <= '0;
L71         rd_bin  <= '0;
L72         dval    <= '0;
L73       end
L74       else begin
L75         if (wr_en) begin
L76           wr_bin  <= wr_bin_nxt;
L77         end
L78         if (rd_en) begin
L79           rd_bin  <= rd_bin_nxt;
L80         end
L81         dval    <= rd_en;
L82       end
L83     end

L86     always @ (posedge clk or posedge rst) begin
L87       if (rst) begin
L88         wr_bin  <= '0;
L89         rd_bin  <= '0;
L90         dval    <= '0;
L91       end
L92       else begin
L93         if (wr_en) begin
L94           wr_bin  <= wr_bin_nxt;
L95         end
L96         if (rd_en) begin
L97           rd_bin  <= rd_bin_nxt;
L98         end
L99         dval    <= rd_en;
L100      end
L101    end

L105  assign wr_bin_nxt  = wr_bin + 1;

L106  assign rd_bin_nxt  = rd_bin + 1;

L108  assign over        = wr &  full;

L109  assign wr_en       = wr & ~full;

L111  assign under       = rd &  empty;

L112  assign rd_en       = rd & ~empty;

L122    always_ff @(posedge clk) begin
L123      if (rst) begin
L124        count    <= '0;
L125        aempty   <= '1;
L126        empty    <= '1;
L127        afull    <= '1;
L128        full     <= '1;
L129      end
L130      else begin
L131        count    <= count_nxt;
L132        aempty   <= (count_nxt < ALMOST_EMPTY+1);
L133        empty    <= (count_nxt == 1) ? rd : ~|count_nxt;
L134        afull    <= (count_nxt > (ALMOST_FULL-1));
L135        full     <= (count_nxt == BUF_DEPTH-1) ? wr : (count_nxt == BUF_DEPTH);
L136      end
L137    end

L140    always_ff @(posedge clk or posedge rst) begin
L141      if (rst) begin
L142        count    <= '0;
L143        aempty   <= '1;
L144        empty    <= '1;
L145        afull    <= '1;
L146        full     <= '1;
L147      end
L148      else begin
L149        count    <= count_nxt;
L150        aempty   <= (count_nxt < ALMOST_EMPTY+1);
L151        empty    <= (count_nxt == 1) ? rd : ~|count_nxt;
L152        afull    <= (count_nxt > (ALMOST_FULL-1));
L153        full     <= (count_nxt == BUF_DEPTH-1) ? wr : (count_nxt == BUF_DEPTH);
L154      end
L155    end

L159  assign count_nxt = wr_bin - rd_bin;

L168  assign wr_ptr = wr_bin[ADDR_WIDTH-2:0];

L169  assign rd_ptr = rd_bin[ADDR_WIDTH-2:0];

L176    always_ff @(posedge clk) begin
L177      if (wr_en) begin
L178        lut_mem[wr_ptr] <= din;
L179      end
L180      if (rd_en) begin
L181        dout <= lut_mem[rd_ptr];
L182      end
L183    end

L187    always_ff @(posedge clk) begin
L188      if (wr_en) begin
L189        blk_mem[wr_ptr] <= din;
L190      end
L191      if (rd_en) begin
L192        dout <= blk_mem[rd_ptr];
L193      end
L194    end

L198    always_ff @(posedge clk) begin
L199      if (wr_en) begin
L200        mem[wr_ptr] <= din;
L201      end
L202      if (rd_en) begin
L203        dout <= mem[rd_ptr];
L204      end
L205    end
```

行號連結：[L68](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L68-L83)、[L86](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L86-L101)、[L105](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L105-L105)、[L106](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L106-L106)、[L108](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L108-L108)、[L109](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L109-L109)、[L111](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L111-L111)、[L112](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L112-L112)、[L122](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L122-L137)、[L140](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L140-L155)、[L159](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L159-L159)、[L168](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L168-L168)、[L169](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L169-L169)、[L176](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L176-L183)、[L187](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L187-L194)、[L198](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/sc_fifo.sv#L198-L205)

</details>
