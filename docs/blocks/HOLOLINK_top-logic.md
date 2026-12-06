# `HOLOLINK_top`：頂層 glue

位置：[`HOLOLINK_top`](README.md) › **頂層 glue**

本層邏輯：本模組自己的 always / assign（方塊圖上的黃色六角形），init_done 閘控・MAC 位址・pause 合併。回到模組頁：[`HOLOLINK_top`](README.md)。

## 概要

頂層自己的 always / assign：`init_done` 閘控（初始化完成前擋住部分輸出）、裝置 MAC / IP 位址的組合，以及把各 SIF TX 的 pause 請求合併成每個 host 埠一個。

## 參考：訊號與原始碼

<details markdown="1"><summary>點開：這段邏輯的進出訊號與 RTL</summary>

### 訊號

→ 表示由這段邏輯送出，← 表示送進來。

| 方向 | 對象 | 訊號 |
|---|---|---|
| ← | `u_eeprom_info` | `eeprom_crc_err`、`eeprom_dval`、`eeprom_mac_addr` |
| ← | `u_glb_ctrl` | `hsb_ctrl` |
| ← | `其他（輸入埠）` | `i_enum_vld`、`i_mac_addr` |
| ← | `u_ptp_top` | `ptp_frac_nano_sec`、`ptp_tx_axis_tvalid` |
| ← | `u_ptp_apb_cdc` | `ptp_nano_sec_sync_apb`、`ptp_sec_sync_apb`、`ptp_sync_apb_valid` |
| ← | `u_ptp_hif_cdc` | `ptp_sync_hif_valid` |
| ← | `u_tx_stream_buffer` | `tx_pause_req` |
| → | `rx_parser` | `dev_mac_addr` |
| → | `u_rx_ls_parser` | `dev_mac_addr` |
| → | `u_ptp_top` | `dev_mac_addr` |
| → | `u_dp_pkt_top` | `dev_mac_addr` |
| → | `u_pause_gen` | `dev_mac_addr`、`host_pause_req` |
| → | `其他（輸出埠）` | `i_ptp_sec`、`o_init_done` |
| → | `u_init_done_sync` | `init_done` |

### 原始碼

**宣告**

```systemverilog
L187    logic [`SENSOR_RX_IF_INST-1:0] sif_rx_clk;
L188    logic [`SENSOR_RX_IF_INST-1:0] sif_rx_rst;
L198    logic [NUM_SENSOR_RX-1:0] sif_rx_clk;
L199    logic [NUM_SENSOR_RX-1:0] sif_rx_rst;
L211    logic [`SENSOR_TX_IF_INST-1:0] sif_tx_clk;
L212    logic [`SENSOR_TX_IF_INST-1:0] sif_tx_rst;
L221    logic [0:0] sif_tx_clk;
L222    logic [0:0] sif_tx_rst;
L274  logic                       init_done_hif_clk;
L275  logic                       pps;
L276  logic [47:0]                ptp_sec;
L277  logic [ENUM_DWIDTH-1:0]     enum_data;
L279  logic [47               :0] dev_mac_addr                  [`HOST_IF_INST];
L280  logic [31               :0] dev_ip_addr                   [`HOST_IF_INST];
L281  logic [31 :0]               eeprom_base_ip_addr;
L282  logic                       eeprom_ip_addr_vld_hif_clk;
L284  logic [`HOST_IF_INST-1  :0] stx_axis_tvalid;
L285  logic [`HOST_WIDTH-1    :0] stx_axis_tdata               [`HOST_IF_INST];
L286  logic [`HOST_IF_INST-1  :0] stx_axis_tlast;
L287  logic [`HOST_IF_INST-1  :0] stx_axis_tuser;
L288  logic [`HOSTKEEP_WIDTH-1:0] stx_axis_tkeep               [`HOST_IF_INST];
L290  logic [`HOST_IF_INST-1  :0] ack_axis_tvalid;
L291  logic [`HOST_WIDTH-1    :0] ack_axis_tdata               [`HOST_IF_INST];
L292  logic [`HOST_IF_INST-1  :0] ack_axis_tlast;
L293  logic [VLAN_TUSER-1:0]      ack_axis_tuser               [`HOST_IF_INST];
L294  logic [`HOSTKEEP_WIDTH-1:0] ack_axis_tkeep               [`HOST_IF_INST];
L295  logic [`HOST_IF_INST-1  :0] ack_axis_tready;
L297  logic [`HOST_IF_INST-1  :0] brx_axis_tvalid;
L298  logic [`HOST_WIDTH-1    :0] brx_axis_tdata               [`HOST_IF_INST-1:0];
L299  logic [`HOST_IF_INST-1  :0] brx_axis_tlast;
L300  logic [                1:0] brx_axis_tuser               [`HOST_IF_INST-1:0];
L301  logic [`HOSTKEEP_WIDTH-1:0] brx_axis_tkeep               [`HOST_IF_INST-1:0];
L302  logic [`HOST_IF_INST-1  :0] brx_axis_tready;
L304  logic [`HOST_IF_INST-1  :0] btx_axis_tvalid;
L305  logic [`HOST_WIDTH-1    :0] btx_axis_tdata               [`HOST_IF_INST-1:0];
L306  logic [`HOST_IF_INST-1  :0] btx_axis_tlast;
L307  logic [VLAN_TUSER-1     :0] btx_axis_tuser               [`HOST_IF_INST-1:0];
L308  logic [`HOSTKEEP_WIDTH-1:0] btx_axis_tkeep               [`HOST_IF_INST-1:0];
L309  logic [`HOST_IF_INST  -1:0] btx_axis_tready;
L311  logic [71               :0] dest_info                    [`HOST_IF_INST];
L313  logic [`HOST_IF_INST-1  :0] ptp_rx_axis_tvalid;
L314  logic [`HOST_WIDTH-1    :0] ptp_rx_axis_tdata            [`HOST_IF_INST];
L315  logic [`HOST_IF_INST-1  :0] ptp_rx_axis_tlast;
L316  logic [VLAN_TUSER-1:0]      ptp_rx_axis_tuser            [`HOST_IF_INST];
L317  logic [`HOSTKEEP_WIDTH-1:0] ptp_rx_axis_tkeep            [`HOST_IF_INST];
L318  logic [`HOST_IF_INST-1  :0] ptp_rx_axis_tready;
L320  logic [`HOST_IF_INST-1  :0] lso_axis_tvalid;
L321  logic [`HOST_WIDTH-1    :0] lso_axis_tdata;
L322  logic                       lso_axis_tlast;
L323  logic [VLAN_TUSER-1:0]      lso_axis_tuser;
L324  logic [`HOSTKEEP_WIDTH-1:0] lso_axis_tkeep;
L325  logic [`HOST_IF_INST-1  :0] lso_axis_tready;
L327  logic [`HOST_IF_INST-1 :0]  lsi_axis_tvalid;
L328  logic [AXI_LS_DWIDTH-1 :0]  lsi_axis_tdata               [`HOST_IF_INST];
L329  logic [`HOST_IF_INST-1:0]   lsi_axis_tlast;
L330  logic [VLAN_TUSER+NUM_LS_RX_INST-1:0] lsi_axis_tuser     [`HOST_IF_INST];
L331  logic [AXI_LS_KWIDTH-1:0]   lsi_axis_tkeep               [`HOST_IF_INST];
L332  logic [`HOST_IF_INST-1:0]   lsi_axis_tready;
L334  logic [`HOST_IF_INST-1  :0] pause_axis_tvalid;
L335  logic [`HOST_WIDTH-1    :0] pause_axis_tdata             [`HOST_IF_INST];
L336  logic [`HOST_IF_INST-1  :0] pause_axis_tlast;
L337  logic [VLAN_TUSER-1     :0] pause_axis_tuser             [`HOST_IF_INST];
L338  logic [`HOSTKEEP_WIDTH-1:0] pause_axis_tkeep             [`HOST_IF_INST];
L339  logic [`HOST_IF_INST-1  :0] pause_axis_tready;
L341  logic [47:0] ptp_sec_sync_hif;
L342  logic [31:0] ptp_nano_sec_sync_hif;
L343  logic        ptp_sync_hif_valid;
L344  logic [47:0] ptp_sec_sync_apb;
L345  logic [31:0] ptp_nano_sec_sync_apb;
L346  logic        ptp_sync_apb_valid;
L348  logic [`HOST_IF_INST-1  :0] pkt_inc;
L350  logic [`HOST_IF_INST-1:0] ptp_val;
L351  logic [31:0]              ptp_nano_sec;
L352  logic [47:0]              ptp_frac_nano_sec;
L353  logic                     ptp_en_sync_rx;
L354  logic [7:0]               hsb_stat;
L358  logic [31:0]  event_vec;
L359  logic         spi_busy;
L360  logic         i2c_busy;
L361  logic         uart_irq;
L363  logic [`HOST_IF_INST-1  :0] is_ptp_sync_msg;
L371    logic [`SENSOR_TX_IF_INST-1:0] stx_is_ready;
L373    logic [0:0] stx_is_ready;
L525  logic [1:0] event_internal_int;
L534  logic         init_done;
L535  logic         sys_init_done;
L536  logic         eeprom_dval;
L564  logic eeprom_dval_r;
L595  logic [N_MIN_REG_INST-1:0]   apb_psel;
L596  logic                        apb_penable;
L597  logic [31:0]                 apb_paddr;
L598  logic [31:0]                 apb_pwdata;
L599  logic                        apb_pwrite;
L600  logic [N_MIN_REG_INST-1:0]   apb_pready;
L601  logic [31:0]                 apb_prdata [N_MIN_REG_INST-1:0];
L602  logic [N_MIN_REG_INST-1:0]   apb_pserr;
L672  logic [`HOST_IF_INST  -1:0] ptp_tx_axis_tvalid;
L673  logic [`HOST_IF_INST  -1:0] ptp_tx_axis_tvalid_gated;
L674  logic [`HOST_WIDTH    -1:0] ptp_tx_axis_tdata [`HOST_IF_INST];
L675  logic [`HOST_IF_INST  -1:0] ptp_tx_axis_tlast;
L676  logic [VLAN_TUSER     -1:0] ptp_tx_axis_tuser [`HOST_IF_INST];
L677  logic [`HOSTKEEP_WIDTH-1:0] ptp_tx_axis_tkeep [`HOST_IF_INST];
L678  logic [`HOST_IF_INST  -1:0] ptp_tx_axis_tready;
L756    logic sec_r;
L773  logic [63:0] hsb_ctrl;
L810  logic [47 :0] eeprom_mac_addr;
L811  logic         eeprom_ip_addr_vld;
L812  logic [15 :0] eeprom_board_id;
L813  logic [159:0] eeprom_board_ver;
L814  logic [55 :0] eeprom_board_sn;
L815  logic [15 :0] eeprom_dev_ver;
L816  logic [15 :0] eeprom_dev_crc;
L817  logic [31 :0] eeprom_misc;
L818  logic         eeprom_crc_err;
L905  logic [`HOST_IF_INST-1  :0] dp_axis_tvalid;
L906  logic [`HOST_IF_INST-1  :0] dp_axis_tlast;
L907  logic [`HOST_WIDTH-1    :0] dp_axis_tdata    [`HOST_IF_INST];
L908  logic [`HOSTKEEP_WIDTH-1:0] dp_axis_tkeep    [`HOST_IF_INST];
L909  logic [VLAN_TUSER-1     :0] dp_axis_tuser   [`HOST_IF_INST];
L910  logic [`HOST_IF_INST-1  :0] dp_axis_tready;
L913  logic [PORT_NUM-1       :0] tx_axis_tvalid  [`HOST_IF_INST];
L914  logic [PORT_NUM-1       :0] tx_axis_tlast   [`HOST_IF_INST];
L915  logic [`HOST_WIDTH-1    :0] tx_axis_tdata   [`HOST_IF_INST][PORT_NUM];
L916  logic [`HOSTKEEP_WIDTH-1:0] tx_axis_tkeep   [`HOST_IF_INST][PORT_NUM];
L917  logic [VLAN_TUSER-1     :0] tx_axis_tuser   [`HOST_IF_INST][PORT_NUM];
L918  logic [PORT_NUM-1       :0] tx_axis_tready  [`HOST_IF_INST];
L920  logic [`HOST_IF_INST-1  :0] del_req_val;
L1038   logic                         spi_csn;
L1039   logic                         spi_sck;
L1040   logic [3                  :0] spi_oen;
L1041   logic [3                  :0] spi_sdio_i;
L1042   logic [3                  :0] spi_sdio_o;
L1043   logic [$clog2(`SPI_INST)-1:0] spi_bus_en;
L1088   logic                         i2c_scl_i;
L1089   logic                         i2c_sda_i;
L1090   logic                         i2c_scl_en;
L1091   logic                         i2c_sda_en;
L1092   logic [$clog2(`I2C_INST)-1:0] i2c_bus_en;
```

**本模組全部的 assign / always**（[原始檔](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv)）

```systemverilog
L193    assign sif_rx_clk   = i_sif_rx_clk;

L194    assign o_sif_rx_rst = sif_rx_rst;

L204    assign s_apb_s2m_sen_rx = '{default:0};

L205    assign sif_rx_clk       = 1'b0;

L217    assign sif_tx_clk   = i_sif_tx_clk;

L218    assign o_sif_tx_rst = sif_tx_rst;

L227    assign s_apb_s2m_sen_tx = '{default:0};

L228    assign sif_tx_clk       = 1'b0;

L356  assign hsb_stat = {7'h0, ptp_en_sync_rx};

L374    assign stx_is_ready = 1'b1;

L381      assign  o_hif_axis_tready             [i] = init_done_hif_clk;

L455      assign s_apb_s2m_host [(i*num_host_mod)+ctrl_evt].pready   = 0;

L456      assign s_apb_s2m_host [(i*num_host_mod)+ctrl_evt].prdata   = 0;

L457      assign s_apb_s2m_host [(i*num_host_mod)+ctrl_evt].pserr    = 0;

L464  assign s_apb_s2m_ram [2] = w_apb_qp_ram [0];

L526  assign event_internal_int = '0; // Driven within ctrl_bus_evt_int

L528  assign event_vec = {i_sif_event,11'h0,uart_irq,event_internal_int,spi_busy,i2c_busy};

L553    assign m_apb_m2s [1] = '{default:0};

L554    always_ff @(posedge i_apb_clk) begin
L555      if (o_apb_rst) begin
L556        sys_init_done <= 1'b0;
L557      end
L558      else begin
L559        sys_init_done <= 1'b1;
L560      end
L561    end

L565  always_ff @(posedge i_apb_clk) begin
L566    if (o_apb_rst) begin
L567      init_done     <= 1'b0;
L568      eeprom_dval_r <= 1'b0;
L569    end
L570    else begin
L571      if (eeprom_dval) begin
L572        eeprom_dval_r <= eeprom_dval;
L573      end
L574  
L575      if (eeprom_dval_r && sys_init_done) begin
L576        init_done <= 1'b1;
L577      end
L578    end
L579  end

L581  assign o_init_done = init_done;

L605    assign o_apb_psel    = apb_psel;

L606    assign o_apb_penable = apb_penable;

L607    assign o_apb_paddr   = apb_paddr;

L608    assign o_apb_pwdata  = apb_pwdata;

L609    assign o_apb_pwrite  = apb_pwrite;

L610    assign apb_pready    = i_apb_pready;

L611    assign apb_prdata    = i_apb_prdata;

L612    assign apb_pserr     = i_apb_pserr;

L614    assign apb_pready    = '0;

L615    assign apb_prdata    = '{default:0};

L616    assign apb_pserr     = '0;

L681    assign ptp_tx_axis_tvalid_gated = 1'b0;

L683    always_comb begin
L684      ptp_tx_axis_tvalid_gated = '0;
L685      ptp_tx_axis_tvalid_gated[0] = ptp_tx_axis_tvalid;
L686    end

L728    assign o_ptp_sec     = ptp_sec;

L729    assign o_ptp_nanosec = ptp_nano_sec;

L730    assign o_pps         = pps;

L734        assign ptp_tx_axis_tdata[i] = '0;

L735        assign ptp_tx_axis_tkeep[i] = '0;

L736        assign ptp_tx_axis_tvalid[i] = '0;

L737        assign ptp_tx_axis_tlast[i] = '0;

L738        assign ptp_tx_axis_tuser[i] = '0;

L743    assign ptp_tx_axis_tdata  = '{default:0};

L744    assign ptp_tx_axis_tkeep  = '{default:0};

L745    assign ptp_tx_axis_tvalid = '{default:0};

L746    assign ptp_tx_axis_tlast  = '{default:0};

L747    assign ptp_tx_axis_tuser  = '{default:0};

L749    assign ptp_en_sync_rx     = 1'b0;

L750    assign ptp_rx_axis_tready = 1'b0;

L751    assign s_apb_s2m_dev[1]   = '{default:0};

L752    assign ptp_sec            = i_ptp_sec;

L753    assign ptp_nano_sec       = i_ptp_nanosec;

L754    assign ptp_frac_nano_sec  = 0;

L757    always_ff @(posedge i_ptp_clk) begin
L758      if (o_ptp_rst) begin
L759        sec_r <= 1'b0;
L760        pps   <= 1'b0;
L761      end
L762      else begin
L763        sec_r <= i_ptp_sec[0];
L764        pps   <= (sec_r != i_ptp_sec[0]) ? 1'b1 : 1'b0;
L765      end
L766    end

L800  assign o_sw_sen_rst = ~hsb_ctrl[63:32];

L801  assign o_sw_sys_rst =  hsb_ctrl[3];

L846        always_ff @(posedge i_apb_clk) begin
L847          dev_mac_addr[i]  <= eeprom_mac_addr + i;
L848        end

L854    assign eeprom_dval      = i_enum_vld;

L855    assign eeprom_mac_addr  = 0;

L856    assign eeprom_board_ver = 0;

L857    assign eeprom_board_sn  = i_board_sn;

L858    assign m_apb_m2s[2]     = '{default:0};

L860    assign eeprom_base_ip_addr = 32'h00000000;

L861    assign eeprom_ip_addr_vld  = 1'b0;

L865        always_ff @(posedge i_apb_clk) begin
L866          dev_mac_addr[i]  <= i_mac_addr[i];
L867        end

L872  assign eeprom_dev_crc   = 'd0;

L873  assign eeprom_misc      = 'd0;

L874  assign eeprom_dev_ver   = HOLOLINK_REV[15:0];

L875  assign eeprom_board_id  = 16'd0;

L877  assign enum_data = {
L878    eeprom_misc[31:0],
L879    eeprom_dev_crc,
L880    eeprom_dev_ver,
L881    eeprom_board_sn,
L882    eeprom_board_ver,
L883    eeprom_board_id
L884  };

L924      assign tx_axis_tvalid[i]             = {btx_axis_tvalid                [i],  // bridge
L925                                              pause_axis_tvalid              [i],  // pause
L926                                              lso_axis_tvalid                [i],  // arp/icmp/udp_loopback
L927                                              ack_axis_tvalid                [i],  // roce ack
L928                                              ptp_tx_axis_tvalid_gated       [i],  // ptp
L929                                              dp_axis_tvalid                 [i]}; // sensor data

L931      assign tx_axis_tlast[i]              = {btx_axis_tlast                 [i],
L932                                              pause_axis_tlast               [i],
L933                                              lso_axis_tlast                    ,
L934                                              ack_axis_tlast                 [i],
L935                                              ptp_tx_axis_tlast              [i],
L936                                              dp_axis_tlast                  [i]};

L938      assign tx_axis_tdata[i]              = '{ dp_axis_tdata                  [i],
L939                                                ptp_tx_axis_tdata              [i],
L940                                                ack_axis_tdata                 [i],
L941                                                lso_axis_tdata                   ,
L942                                                pause_axis_tdata               [i],
L943                                                btx_axis_tdata                 [i]};

L945      assign tx_axis_tkeep[i]              = '{ dp_axis_tkeep                 [i],
L946                                                ptp_tx_axis_tkeep             [i],
L947                                                ack_axis_tkeep                [i],
L948                                                lso_axis_tkeep                   ,
L949                                                pause_axis_tkeep              [i],
L950                                                btx_axis_tkeep                [i]};

L952      assign tx_axis_tuser[i]              = '{ dp_axis_tuser                 [i],
L953                                                ptp_tx_axis_tuser             [i],
L954                                                ack_axis_tuser                [i],
L955                                                lso_axis_tuser                   ,
L956                                                pause_axis_tuser              [i],
L957                                                btx_axis_tuser                [i]};

L959      assign {btx_axis_tready               [i],
L960              pause_axis_tready             [i],
L961              lso_axis_tready               [i],
L962              ack_axis_tready               [i],
L963              ptp_tx_axis_tready            [i],
L964              dp_axis_tready                [i]} = tx_axis_tready[i];

L1045   assign spi_sdio_i = i_spi_sdio[spi_bus_en];

L1048       assign o_spi_csn [i] = (spi_bus_en == i) ? spi_csn    : 1'b1;

L1049       assign o_spi_sck [i] = (spi_bus_en == i) ? spi_sck    : 1'b0;

L1050       assign o_spi_sdio[i] = (spi_bus_en == i) ? spi_sdio_o : 4'h0;

L1051       assign o_spi_oen [i] = (spi_bus_en == i) ? spi_oen    : 4'h0;

L1076   assign s_apb_s2m_per[apb_spi_idx].pready = 0;

L1077   assign s_apb_s2m_per[apb_spi_idx].prdata = 0;

L1078   assign s_apb_s2m_per[apb_spi_idx].pserr = 0;

L1094   assign i2c_scl_i = i_i2c_scl[i2c_bus_en];

L1095   assign i2c_sda_i = i_i2c_sda[i2c_bus_en];

L1099       assign o_i2c_scl_en[i] = (i2c_bus_en == i) ? i2c_scl_en : 1'b1;

L1100       assign o_i2c_sda_en[i] = (i2c_bus_en == i) ? i2c_sda_en : 1'b1;

L1127   assign s_apb_s2m_per[apb_i2c_idx].pready = 0;
```

（只列前 300 行，其餘見原始檔。）

行號連結：[L193](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L193-L193)、[L194](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L194-L194)、[L204](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L204-L204)、[L205](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L205-L205)、[L217](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L217-L217)、[L218](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L218-L218)、[L227](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L227-L227)、[L228](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L228-L228)、[L356](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L356-L356)、[L374](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L374-L374)、[L381](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L381-L381)、[L455](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L455-L455)、[L456](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L456-L456)、[L457](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L457-L457)、[L464](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L464-L464)、[L526](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L526-L526)、[L528](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L528-L528)、[L553](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L553-L553)、[L554](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L554-L561)、[L565](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L565-L579)、[L581](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L581-L581)、[L605](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L605-L605)、[L606](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L606-L606)、[L607](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L607-L607)、[L608](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L608-L608)、[L609](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L609-L609)、[L610](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L610-L610)、[L611](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L611-L611)、[L612](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L612-L612)、[L614](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L614-L614)、[L615](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L615-L615)、[L616](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L616-L616)、[L681](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L681-L681)、[L683](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L683-L686)、[L728](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L728-L728)、[L729](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L729-L729)、[L730](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L730-L730)、[L734](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L734-L734)、[L735](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L735-L735)、[L736](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L736-L736)

</details>
