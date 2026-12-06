# `apb_intc_top`：本層邏輯

位置：[`HOLOLINK_top`](../README.md) › [`apb_intc_top`](apb_intc_top.md) › **本層邏輯**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形）。回到模組頁：[`apb_intc_top`](apb_intc_top.md)。

## 概要

兩件事。(1) APB 逾時看門狗：`penable` 拉起後 `err_wd_cnt` 每拍加一，數到 256（`err_wd_cnt[8]`）時 `apb_timeout` 成立並停止計數；這個旗標送到每一個 `apb_switch`；逾時時 `apb_switch` 以錯誤結束該筆存取。請求結束後計數清零。(2) 外部 APB 埠的打包：把 `N_EXT_APB` 個外接從端的 `psel` 拉成輸出向量 `o_apb_psel`，並把外部送回的 `pready`、`prdata`、`pserr` 組回內部的 `apb_s2m_ext` 結構；沒有外接埠的設定下 `o_apb_psel` 固定為 0。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `其他（輸入埠）` | `i_apb_prdata`、`i_apb_pready`、`i_apb_pserr` |
| → | `u_apb_switch` | `apb_timeout` |
| → | `u_apb_switch_int` | `apb_timeout` |
| → | `u_apb_switch_peri` | `apb_timeout` |
| → | `u_apb_switch_roce` | `apb_timeout` |
| → | `u_apb_switch_glb` | `apb_timeout` |
| → | `u_apb_switch_sensor_txrx` | `apb_timeout` |
| → | `u_apb_switch_sensor_rx_ch` | `apb_timeout` |
| → | `u_apb_switch_sensor_rx` | `apb_timeout` |
| → | `u_apb_switch_sensor_tx_ch` | `apb_timeout` |
| → | `u_apb_switch_sensor_tx` | `apb_timeout` |
| → | `u_apb_switch_host_ch` | `apb_timeout` |
| → | `u_apb_switch_host` | `apb_timeout` |
| → | `其他（輸出埠）` | `o_apb_psel` |

### 原始碼

**宣告**

```systemverilog
L79   logic m2s_penable;
L87   logic                apb_timeout;
L88   logic [8:0]          err_wd_cnt;
L461  logic [N_EXT_APB-1:0] apb_psel;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv)）

```systemverilog
L80   always_comb begin
L81     m2s_penable = 0;
L82     for (int i=0;i<N_EXT_APB+1;i++) begin
L83       m2s_penable = m2s_penable | s_apb_m2s[i].penable;
L84     end
L85   end

L89   assign apb_timeout = err_wd_cnt[8];

L91   always_ff @(posedge i_aclk) begin
L92     if (i_arst) begin
L93       err_wd_cnt <= '0;
L94     end
L95     else begin
L96       // Error timer
L97       err_wd_cnt <= '0;
L98       if (m2s_penable && !apb_timeout) begin
L99         err_wd_cnt <= err_wd_cnt + 1'b1;
L100      end
L101    end
L102  end

L199  assign o_apb_m2s_per[apb_spi_idx] = s_apb_m2s_ls_peri[0];

L200  assign s_apb_s2m_ls_peri[0]       = i_apb_s2m_per[apb_spi_idx];

L202  assign o_apb_m2s_per[apb_i2c_idx] = s_apb_m2s_ls_peri[1];

L203  assign s_apb_s2m_ls_peri[1]       = i_apb_s2m_per[apb_i2c_idx];

L205  assign o_apb_m2s_per[apb_uart_idx] = s_apb_m2s_ls_peri[2];

L206  assign s_apb_s2m_ls_peri[2]        = i_apb_s2m_per[apb_uart_idx];

L212  assign s_apb_s2m_int[4]           = '{default:0};

L213  assign s_apb_s2m_int[5]           = '{default:0};

L215  assign o_apb_m2s_bridge           = s_apb_m2s_int[6];

L216  assign s_apb_s2m_int[6]           = i_apb_s2m_bridge;

L239  assign s_apb_s2m_roce[1] = i_apb_s2m_ram[0];

L240  assign o_apb_m2s_ram[0]    = s_apb_m2s_roce[1];

L242  assign s_apb_s2m_roce[2] = i_apb_s2m_ram[1];

L243  assign o_apb_m2s_ram[1]     = s_apb_m2s_roce[2];

L245  assign s_apb_s2m_roce[3] = i_apb_s2m_ram[2];

L246  assign o_apb_m2s_ram[2]    = s_apb_m2s_roce[3];

L385    assign o_apb_m2s_sen_tx = '{default:0};

L458  assign apb_m2s_ext            = s_apb_m2s[1:N_EXT_APB];

L459  assign s_apb_s2m[1:N_EXT_APB] = apb_s2m_ext;

L463  always_comb begin
L464    for (int i=0; i<N_EXT_APB; i++) begin
L465      apb_psel   [i]        = apb_m2s_ext [i].psel;
L466      apb_s2m_ext[i].pready = i_apb_pready[i];
L467      apb_s2m_ext[i].prdata = i_apb_prdata[i];
L468      apb_s2m_ext[i].pserr  = i_apb_pserr [i];
L469    end
L470  end

L472  assign o_apb_psel    = apb_psel;

L473  assign o_apb_penable = apb_m2s_ext[0].penable;

L474  assign o_apb_paddr   = apb_m2s_ext[0].paddr;

L475  assign o_apb_pwdata  = apb_m2s_ext[0].pwdata;

L476  assign o_apb_pwrite  = apb_m2s_ext[0].pwrite;

L479    assign o_apb_psel    = '0;

L480    assign o_apb_penable = '0;

L481    assign o_apb_paddr   = '0;

L482    assign o_apb_pwdata  = '0;

L483    assign o_apb_pwrite  = '0;
```

行號連結：[L80](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L80-L85)、[L89](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L89-L89)、[L91](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L91-L102)、[L199](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L199-L199)、[L200](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L200-L200)、[L202](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L202-L202)、[L203](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L203-L203)、[L205](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L205-L205)、[L206](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L206-L206)、[L212](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L212-L212)、[L213](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L213-L213)、[L215](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L215-L215)、[L216](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L216-L216)、[L239](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L239-L239)、[L240](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L240-L240)、[L242](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L242-L242)、[L243](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L243-L243)、[L245](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L245-L245)、[L246](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L246-L246)、[L385](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L385-L385)、[L458](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L458-L458)、[L459](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L459-L459)、[L463](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L463-L470)、[L472](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L472-L472)、[L473](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L473-L473)、[L474](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L474-L474)、[L475](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L475-L475)、[L476](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L476-L476)、[L479](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L479-L479)、[L480](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L480-L480)、[L481](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L481-L481)、[L482](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L482-L482)、[L483](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/apb_intc_top.sv#L483-L483)

</details>
