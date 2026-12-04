# `dp_pkt_top`

圖例：雙框是本身還有子 instance 的模組（有自己的頁面），單框是葉節點；外框（subgraph）是 generate for / if / else 或 `ifdef 區塊，標題是模式名稱、條件或迴圈份數（`× N_HOST` 表示每個 host 埠一份）；膠囊形是本模組的埠；六角形是本模組自己的 always / assign 邏輯（FSM、RAM 陣列、拼接等），名稱取自 [`tools/blocks_notes.py`](../../../tools/blocks_notes.py) 的人工註解；實線是 axis / APB，虛線是其他訊號。連線由埠的方向與 net 名稱推出：兩個 instance 之間直接相連（或只經過 `assign`）時畫在兩者之間，經過本模組暫存器、FSM 的訊號接到六角形；時脈與 reset 不畫。

原始碼：[`fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv`](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv)（1688 行）。上層：[`HOLOLINK_top`](../README.md)（`u_dp_pkt_top`）。行為說明見 [dp_pkt_top](../../modules/dp_pkt_top.md)。

Data Plane 封包器。上半是全系統共用的一份：`axis_sif_arb`（rrarb）選出 VP，header FSM 讀設定 RAM 與狀態 / CRC / Eth 三個 RAM 算出 header 向量，交給**唯一一個** `hdr_formation`（dp_pkt_hdr）轉成 AXIS；FSM 在 HDR_WAIT 等它不忙才回 IDLE，所以各 host 埠的 header 是輪流產生的。下半是每個 host 埠一份：`dp_data_inst`（dp_pkt）搬 payload 與算 frame CRC、`gen_hdr_mux` 把 header 與 payload 拼成一個封包、`u_roce_icrc` 附加 ICRC（CoE 直通）。狀態、CRC、Eth RAM 是本模組內的分散式 RAM 陣列，不是 instance。

```mermaid
flowchart LR
  in0(["APB"])
  in1(["i_axis_*"])
  in2(["其他"])
  lg_fsm{{"header FSM（roce_state）<br/>IDLE→LOAD_STS→GRANT→CALC→STORE→HDR_WAIT"}}
  lg_sts{{"狀態 RAM（sts_ram）<br/>psn・buf_ptr・vaddr・frame_num"}}
  lg_crcram{{"CRC RAM（crc_ram）<br/>frame CRC 中間值"}}
  lg_ethram{{"Eth RAM（eth_ram）<br/>MAC・IP・UDP・checksum・VLAN"}}
  n2[["u_dp_pkt_ts<br/>dp_pkt_ts"]]
  n3[["u_config_ram<br/>s_apb_ram"]]
  n4["axis_sif_arb<br/>rrarb"]
  n5[["hdr_formation<br/>dp_pkt_hdr"]]
  subgraph sg0["每個 host 埠 × N_HOST（gen_hdr_mux）"]
    lg_stitch{{"header + payload 拼接<br/>dout_axis"}}
  end
  subgraph sg1["每個 host 埠 × N_HOST（gen_host_rx_axis）"]
    n0[["u_reg_map<br/>s_apb_reg"]]
    n1[["dp_data_inst<br/>dp_pkt"]]
  end
  subgraph sg2["每個 host 埠 × N_HOST（gen_roce_icrc）"]
    n7[["u_roce_icrc<br/>roce_icrc"]]
    subgraph sg3["N_INPT #gt; 16 時多一級暫存"]
      n6["u_axis_reg<br/>axis_reg"]
    end
  end
  out16(["o_axis_*"])
  in0 -->|"APB"| n0
  in0 -->|"APB"| n3
  in1 -->|"axis"| n1
  in2 -.->|"i_cur_ptp, i_sof"| n2
  in2 -.->|"hdr_coe_be, hdr_roce_be"| n5
  lg_fsm -.->|"stat_reg"| n0
  lg_fsm -->|"axis +4"| n1
  lg_fsm -.->|"ram_rd, sif_gnt_idx_r"| n2
  lg_fsm -.->|"4 條訊號"| n3
  lg_fsm -.->|"arb_idle, sif_req"| n4
  lg_fsm -->|"axis +4"| n5
  lg_stitch -->|"axis"| n6
  n0 -.->|"ctrl_reg"| lg_fsm
  n1 -->|"axis +6"| lg_fsm
  n1 -->|"axis"| lg_stitch
  n2 -.->|"sof_ptp"| lg_fsm
  n3 -.->|"cfg_ram_data, cfg_ram_rd_valid"| lg_fsm
  n4 -.->|"sif_gnt, sif_gnt_idx_arb"| lg_fsm
  n5 -.->|"hdr_is_busy"| lg_fsm
  n5 -->|"axis"| lg_stitch
  n6 -.->|"hdr_axis_tready"| n5
  n6 -->|"axis +1"| n7
  n7 -.->|"hdr_axis_tready"| n5
  n7 -->|"axis"| out16
  lg_fsm <-->|"讀（LOAD_STS）／回寫（STORE）"| lg_sts
  lg_fsm <-->|"讀／回寫"| lg_crcram
  lg_fsm <-->|"寫（fsm_cnt 17）／讀"| lg_ethram
```

| Instance | Module | 所在區塊 | 原始碼 | 方塊圖 |
|---|---|---|---|---|
| `u_reg_map` | `s_apb_reg` | for `gen_host_rx_axis`（i<N_HOST） | [L125](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L125-L131) | [s_apb_reg](../lib/s_apb_reg.md) |
| `dp_data_inst` | `dp_pkt` | for `gen_host_rx_axis`（i<N_HOST） | [L154](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L154-L159) | [dp_pkt](dp_pkt.md) |
| `u_dp_pkt_ts` | `dp_pkt_ts` |  | [L206](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L206-L208) | [dp_pkt_ts](dp_pkt_ts.md) |
| `u_config_ram` | `s_apb_ram` |  | [L249](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L249-L253) | [s_apb_ram](../lib/s_apb_ram.md) |
| `axis_sif_arb` | `rrarb` |  | [L711](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L711-L713) |  |
| `hdr_formation` | `dp_pkt_hdr` |  | [L1402](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1402-L1411) | [dp_pkt_hdr](dp_pkt_hdr.md) |
| `u_axis_reg` | `axis_reg` | for `gen_roce_icrc`（n<N_HOST）；if（N_INPT > 16） | [L1526](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1526-L1528) |  |
| `u_roce_icrc` | `roce_icrc` | for `gen_roce_icrc`（n<N_HOST） | [L1549](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1549-L1552) | [roce_icrc](../lib/roce_icrc.md) |
| `assert_dp_pkt_input_axis` | `axis_checker` | `ifdef ASSERT_ON`；for `gen_axis_inp_check`（gi < N_INPT）；assertion，不畫 | [L1598](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1598-L1610) |  |
| `assert_dp_pkt_output_axis` | `axis_checker` | `ifdef ASSERT_ON`；for `gen_axis_out_check`（go < N_HOST）；assertion，不畫 | [L1659](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1659-L1671) |  |

<details><summary>連線明細</summary>

| 從 | 到 | 種類 | 訊號 |
|---|---|---|---|
| `u_config_ram` | `header FSM（roce_state）` | cfg_ram_data, cfg_ram_rd_valid | `cfg_ram_data`、`cfg_ram_rd_valid` |
| `u_axis_reg` | `u_roce_icrc` | axis +1 | `crc_en`、`dreg_axis_tdata`、`dreg_axis_tkeep`、`dreg_axis_tlast`、`dreg_axis_tuser`、`dreg_axis_tvalid` |
| `dp_data_inst` | `header FSM（roce_state）` | axis +6 | `crc_idx`、`crc_out`、`crc_valid`、`hif_not_busy_soon`、`sif_tlast`、`unsync`、`unsync_cnt` |
| `dp_data_inst` | `header + payload 拼接` | axis | `dp_axis_tdata`、`dp_axis_tkeep`、`dp_axis_tlast`、`dp_axis_tvalid` |
| `u_reg_map` | `header FSM（roce_state）` | ctrl_reg | `ctrl_reg` |
| `hdr_formation` | `header + payload 拼接` | axis | `hdr_axis_tdata`、`hdr_axis_tkeep`、`hdr_axis_tlast`、`hdr_axis_tuser`、`hdr_axis_tvalid` |
| `hdr_formation` | `header FSM（roce_state）` | hdr_is_busy | `hdr_is_busy` |
| `APB（輸入）` | `u_reg_map` | APB | `i_apb_m2s` |
| `APB（輸入）` | `u_config_ram` | APB | `i_apb_m2s_cfg` |
| `i_axis_*（輸入）` | `dp_data_inst` | axis | `i_axis_tdata`、`i_axis_tkeep`、`i_axis_tlast`、`i_axis_tuser`、`i_axis_tvalid` |
| `其他（輸入）` | `u_dp_pkt_ts` | i_cur_ptp, i_sof | `i_cur_ptp`、`i_sof` |
| `其他（輸入）` | `hdr_formation` | hdr_coe_be, hdr_roce_be | `hdr_coe_be`、`hdr_roce_be` |
| `u_roce_icrc` | `o_axis_*（輸出）` | axis | `o_axis_tdata`、`o_axis_tkeep`、`o_axis_tlast`、`o_axis_tuser`、`o_axis_tvalid` |
| `axis_sif_arb` | `header FSM（roce_state）` | sif_gnt, sif_gnt_idx_arb | `sif_gnt`、`sif_gnt_idx_arb` |
| `u_dp_pkt_ts` | `header FSM（roce_state）` | sof_ptp | `sof_ptp` |
| `header FSM（roce_state）` | `axis_sif_arb` | arb_idle, sif_req | `arb_idle`、`sif_req` |
| `header FSM（roce_state）` | `u_config_ram` | 4 條訊號 | `cfg_ram_rd_en`、`cfg_ram_wr_en`、`cfg_ram_wrdata`、`w_cfg_ram_addr` |
| `header FSM（roce_state）` | `dp_data_inst` | axis +4 | `crc_in`、`cur_pkt_len`、`pkt_len_en`、`sif_gnt_idx_r`、`sif_tlast_done` |
| `header + payload 拼接` | `u_axis_reg` | axis | `dout_axis_tdata`、`dout_axis_tkeep`、`dout_axis_tlast`、`dout_axis_tuser`、`dout_axis_tvalid`、`hif_is_1722b` |
| `header FSM（roce_state）` | `hdr_formation` | axis +4 | `hdr_trigger`、`hif_tuser`、`w_hdr_type`、`wr_imm_be`、`wr_imm_pkt_be` |
| `header FSM（roce_state）` | `u_dp_pkt_ts` | ram_rd, sif_gnt_idx_r | `ram_rd`、`sif_gnt_idx_r` |
| `header FSM（roce_state）` | `u_reg_map` | stat_reg | `stat_reg` |
| `u_axis_reg` | `hdr_formation` | hdr_axis_tready | `hdr_axis_tready` |
| `u_roce_icrc` | `hdr_formation` | hdr_axis_tready | `hdr_axis_tready` |

</details>

## 本目錄的其他頁面

- [`dp_pkt`](dp_pkt.md)
- [`dp_pkt_ts`](dp_pkt_ts.md)
- [`dp_pkt_hdr`](dp_pkt_hdr.md)
