# `dp_ram`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`spi_ctrl_fsm`](../spi_ctrl_fsm/README.md) › [`dp_ram`](dp_ram.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`dp_ram`](dp_ram.md)。

## 概要

雙埠 RAM 的行為模型，依參數選三種記憶體樣式（`lut_mem` 分散式、`blk_mem` block RAM、`mem` 一般）與兩種結構：TDP（真雙埠，A、B 各自時脈、各自可寫）或 SDP（簡單雙埠，A 寫、B 讀，同用 `clk_a`）。每個埠在 `en` 時讀出（read-first：同拍寫入時讀到舊值），寫入由 `we` 控制；讀出延遲一拍（`rd_data_*` 暫存）。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `addr_a`、`addr_b`、`din_a`、`din_b`、`en_a`、`en_b`、`we_a`、`we_b` |
| → | `其他（輸出埠）` | `dout_a`、`dout_b` |

### 原始碼

**宣告**

```systemverilog
L39   logic [DATA_WIDTH-1:0] mem     [RAM_DEPTH];
L47   logic [DATA_WIDTH-1:0] rd_data_a;
L89   logic [DATA_WIDTH-1:0] rd_data_b;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv)）

```systemverilog
L51       always @ (posedge clk_a) begin : port_a
L52         if (en_a) begin
L53           if (we_a) begin
L54             lut_mem[addr_a] <= din_a;
L55           end
L56           rd_data_a     <= lut_mem[addr_a];
L57         end
L58       end

L62       always @ (posedge clk_a) begin : port_a
L63         if (en_a) begin
L64           if (we_a) begin
L65             blk_mem[addr_a] <= din_a;
L66           end
L67           rd_data_a     <= blk_mem[addr_a];
L68         end
L69       end

L73       always @ (posedge clk_a) begin : port_a
L74         if (en_a) begin
L75           if (we_a) begin
L76             mem[addr_a] <= din_a;
L77           end
L78           rd_data_a     <= mem[addr_a];
L79         end
L80       end

L95         always @ (posedge clk_b) begin : tdp_port_b
L96           if (en_b) begin
L97             if (we_b) begin
L98               lut_mem[addr_b] <= din_b;
L99             end
L100            rd_data_b     <= lut_mem[addr_b];
L101          end
L102        end

L105        always @ (posedge clk_a) begin : sdp_port_b
L106          if (en_a) begin
L107            rd_data_b <= lut_mem[addr_b];
L108          end
L109        end

L115        always @ (posedge clk_b) begin : tdp_port_b
L116          if (en_b) begin
L117            if (we_b) begin
L118              blk_mem[addr_b] <= din_b;
L119            end
L120            rd_data_b     <= blk_mem[addr_b];
L121          end
L122        end

L125        always @ (posedge clk_a) begin : sdp_port_b
L126          if (en_a) begin
L127            rd_data_b <= blk_mem[addr_b];
L128          end
L129        end

L135        always @ (posedge clk_b) begin : tdp_port_b
L136          if (en_b) begin
L137            if (we_b) begin
L138              mem[addr_b] <= din_b;
L139            end
L140            rd_data_b     <= mem[addr_b];
L141          end
L142        end

L145        always @ (posedge clk_a) begin : sdp_port_b
L146          if (en_a) begin
L147            rd_data_b <= mem[addr_b];
L148          end
L149        end

L155  assign dout_a = rd_data_a;

L156  assign dout_b = rd_data_b;
```

行號連結：[L51](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L51-L58)、[L62](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L62-L69)、[L73](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L73-L80)、[L95](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L95-L102)、[L105](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L105-L109)、[L115](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L115-L122)、[L125](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L125-L129)、[L135](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L135-L142)、[L145](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L145-L149)、[L155](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L155-L155)、[L156](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/dp_ram.sv#L156-L156)

</details>
