"""Hand-written notes for tools/gen_blocks.py: what the RTL structure alone does not say.

NOTES[module] may hold:
  intro    a paragraph printed above the diagram
  logic    named blocks of the module's own always / assign logic, drawn as hexagons.
           Each edge end that goes to the module's own logic is routed to the first block
           whose `nets` regex matches the net name; `group` puts the block in its own frame.
  default  name of the block that takes the nets no `logic` entry matches
  links    extra edges between logic blocks or instances: (from, to, label[, arrow])
  modes    titles for generate frames, keyed by the block label or by an instance inside

Every name here was read from the source at the pinned commit; the diagrams stay generated,
these notes only name and group what the generator found.
"""

NOTES = {
    "HOLOLINK_top": {
        "default": "頂層 glue<br/>init_done 閘控・MAC 位址・pause 合併",
    },

    "dp_pkt_top": {
        "intro": (
            "Data Plane 封包器。上半是全系統共用的一份：`axis_sif_arb`（rrarb）選出 VP，header FSM 讀設定 RAM 與"
            "狀態 / CRC / Eth 三個 RAM 算出 header 向量，交給**唯一一個** `hdr_formation`（dp_pkt_hdr）轉成 AXIS；"
            "FSM 在 HDR_WAIT 等它不忙才回 IDLE，所以各 host 埠的 header 是輪流產生的。下半是每個 host 埠一份："
            "`dp_data_inst`（dp_pkt）搬 payload 與算 frame CRC、`gen_hdr_mux` 把 header 與 payload 拼成一個封包、"
            "`u_roce_icrc` 附加 ICRC（CoE 直通）。狀態、CRC、Eth RAM 是本模組內的分散式 RAM 陣列，不是 instance。"
        ),
        "logic": [
            {"id": "fsm", "label": "header FSM（roce_state）<br/>IDLE→LOAD_STS→GRANT→CALC→STORE→HDR_WAIT",
             "nets": r"^(sif_|arb_idle|cfg_ram|w_cfg_ram|pkt_len_en|cur_pkt_len|hdr_trigger|w_hdr_type|wr_imm|"
                     r"hdr_roce_be|hdr_coe_be|ram_rd|sof_ptp|hdr_is_busy|hif_not_busy_soon|crc_|ctrl_reg|stat_reg|hif_tuser|"
                     r"unsync)"},
            {"id": "sts", "label": "狀態 RAM（sts_ram）<br/>psn・buf_ptr・vaddr・frame_num"},
            {"id": "crcram", "label": "CRC RAM（crc_ram）<br/>frame CRC 中間值"},
            {"id": "ethram", "label": "Eth RAM（eth_ram）<br/>MAC・IP・UDP・checksum・VLAN"},
            {"id": "stitch", "label": "header + payload 拼接<br/>dout_axis", "group": "每個 host 埠 × N_HOST（gen_hdr_mux）",
             "nets": r"^(dp_axis_|hdr_axis_|dout_axis_|hif_is_1722b)"},
        ],
        "links": [
            ("fsm", "sts", "讀（LOAD_STS）／回寫（STORE）", "<-->"),
            ("fsm", "crcram", "讀／回寫", "<-->"),
            ("fsm", "ethram", "寫（fsm_cnt 17）／讀", "<-->"),
        ],
        "details": [
            {"title": "header FSM", "slug": "fsm", "file": "dp_pkt_fsm",
             "text": "一個 FSM 服務所有 VP 與 host 埠。IDLE 時 rrarb 選出 VP；LOAD_STS 到 CALC 逐拍讀這個 VP 的設定 "
                     "word 並算出位址與 header 欄位；到 `fsm_cnt_target` 時做 commit 握手，同時啟動 `dp_pkt`（payload）"
                     "與 `dp_pkt_hdr`（header）；STORE 回寫狀態 RAM；HDR_WAIT 等共用的 header 產生器空下來。中間封包只讀 "
                     "7 個 word，而且 commit 可以等上一包快送完時才發生，所以 header 計算與上一包的傳送重疊"
                     "（見 [performance §3](@/system/performance.md#3-hsb-內部的封包間隔逐拍模型)）。紅色是 preempt："
                     "有 frame 結束待送時放棄資料封包的計算，讓 metadata 先送。"},
            {"title": "header 組裝", "slug": "header", "file": "dp_pkt_header",
             "text": "FSM 讀設定、狀態、Eth RAM 與位址計算的結果，組成 RoCE（70 B）、CoE（46 B）、ImmDt 與 metadata "
                     "四種向量，位元組反轉後交給唯一一個 `hdr_formation` 依 header 類型逐拍送出；每個 host 埠的 "
                     "`gen_hdr_mux` 再把 header 與 `dp_pkt` 的 payload 接成一個封包，經 `roce_icrc` 送往 `eth_pkt`。"},
        ],
        "modes": {
            "gen_host_rx_axis": "每個 host 埠 × N_HOST（gen_host_rx_axis）",
            "gen_roce_icrc": "每個 host 埠 × N_HOST（gen_roce_icrc）",
            "u_axis_reg": "N_INPT > 16 時多一級暫存",
        },
    },

    "packetizer_top": {
        "intro": (
            "`PACKETIZER_ENABLE`（每個 SIF 的合成參數）三選一：**2 = static**（`packetizer_static_inst`，合成時決定的"
            "固定 pattern，執行時用 `pack_scratch` 選）、**1 = programmable**（`packetizer_inst`，排序網路加設定 RAM，"
            "可做任意位元重排）、**0 = bypass**（`bypass_vp`，資料不重排直接寫 VP，只有 VP 0 或 `duplicate` 複製）。"
            "三種模式共用本層的輸入接收、SOF 偵測、背壓與排程 FSM；VP（`virtual_port`）在 static / programmable "
            "時包在子模組裡，bypass 時直接在本層。programmable 模式怎麼用 `pack_ctrl` 與 CLEAR / SORT / VP RAM "
            "排程，見 [packetizer](packetizer.md) 的細節圖。"
        ),
        "logic": [
            {"id": "rx", "label": "輸入接收・SOF 偵測・背壓<br/>pkt_active・last_buf・pack_tready",
             "nets": r"^(i_axis_|sif_sof|out_is_last|last_|w_vp_|pack_tready|buf_)"},
            {"id": "fsm", "label": "排程 FSM<br/>IDLE・WAIT・RUN・WAIT2・PATTERN・PAD",
             "nets": r"^(pack_|PACK_IDLE|state$|ram_|static_pattern|wr_en|stat_reg|ctrl_reg)"},
        ],
        "links": [("rx", "fsm", "收到的 beat（buf_rd_val）")],
        "modes": {
            "gen_static_pack_inst": "static：PACKETIZER_ENABLE = 2（固定 pattern 查表）",
            "gen_pack_inst": "programmable：PACKETIZER_ENABLE = 1（排序網路＋設定 RAM）",
            "gen_bypass_vp": "bypass：PACKETIZER_ENABLE = 0（直接寫 VP）",
        },
    },

    "packetizer": {
        "intro": (
            "programmable 模式（`PACKETIZER_ENABLE = 1`）的資料路徑。輸入先存進 `NUM_CYCLES` 拍的歷史，每個歷史拍"
            "各有一個 `sort_inst`（odd_even_gen）做位元置換，交換點由設定 RAM 的 SORT 組控制；cycle select 從各拍的"
            "排序結果取值，再依 VP RAM 的 select / commit 寫進 `vp_inst`。設定 RAM 依序是 CLEAR、SORT、VP 三組。"
        ),
        "logic": [
            {"id": "hist", "label": "輸入歷史 din_pipe<br/>NUM_CYCLES 拍",
             "nets": r"^(din|sort_din|tuser_pipe|din_\w*_pipe)"},
            {"id": "ram", "label": "設定 RAM<br/>CLEAR・SORT・VP",
             "nets": r"^(ram_|sort_sel|clear|cycle_sel)"},
        ],
        "details": [
            {"title": "排程與設定 RAM", "slug": "prog", "file": "packetizer_prog",
             "text": "排程 FSM 依 `pack_ctrl` 的 `ld_arr`、`max_addr`、`latency` 走過 0 到 `max_addr` 列，每一列決定"
                     "這拍讀不讀新的輸入；同一個列號同時查三組 RAM：SORT 決定每個歷史拍怎麼置換位元，CLEAR 決定每個輸出"
                     "單位取哪個歷史拍（cycle select），VP 決定結果寫進哪個 VP、取哪一段。CLEAR 與 VP 的列號延遲 "
                     "`PACK_PIPE_COUNT` 拍，和排序網路的輸出對齊。RAW10 排程的逐拍時序見 "
                     "[packetizer_raw10](@/timing/packetizer_raw10.svg)。"},
        ],
        "modes": {
            "sort_inst_gen": "每個歷史拍一個 × NUM_CYCLES",
            "VP": "每個 VP × VP_COUNT",
        },
    },

    "virtual_port": {
        "intro": (
            "一個 Virtual Port：依 `{select, commit}` 把 `din[select × VP_SIZE +: VP_SIZE]` 寫進 `axis_buffer`"
            "（雙時脈 FIFO，SIF → HIF），輸出端在 FIFO 還是 almost empty、又沒有 frame 結尾時先不放行，"
            "讓 `dp_pkt` 取資料時不會斷流。"
        ),
        "logic": [
            {"id": "wr", "label": "寫入選擇<br/>select・commit", "nets": r"^(ctrl|din|vp_wr_data|wr_en|in_is_last$)"},
            {"id": "gate", "label": "輸出閘控<br/>almost empty・tlast_buffered", "nets": r"^(fifo_|in_is_last_sync|o_axis_)"},
        ],
    },

    "rx_parser": {
        "intro": (
            "每個 host 埠一份。資料整包進 `u_axis_inp_buffer`（store-and-forward），同時 `axis_to_hdr` 抽出前 58 byte "
            "做欄位抽取與分類，結果與 IPv4 checksum、FCS 分別排進 `hdr_buffer`、`ipv4_buffer`、`fcs_buffer`；"
            "三者都有資料時讀出控制放行一個封包，經 `u_vlan_remove` 剝 VLAN 後依分類送到 STX / PTP / LS / Bridge。"
        ),
        "logic": [
            {"id": "cls", "label": "欄位抽取・分類・IPv4 checksum<br/>is_stx・is_ls・is_ptp・is_btx",
             "nets": r"^(hdr_din|proc_pipeline|parser_|is_|r_is_vlan|r_vlan_tci|i_dev_|o_ptp_sync_msg|hdr_vec|hdr_valid)"},
            {"id": "rd", "label": "讀出控制・分流<br/>hdr_ready → hdr_rden",
             "nets": r"^(hdr_rden|\w*_empty$|ack_pkt|o_stx_axis_tuser|buf_)"},
        ],
        "default": "暫存器・統計",
        "modes": {"u_roce_ack": "RC 時（ENABLE_ROCE_ACK）", "u_vlan_remove": "VLAN_DISABLE = 0"},
    },

    "eth_pkt": {
        "intro": (
            "每個 host 埠一份，封包進 MAC 前的最後一級：`u_data_cmd_arb` 以封包為單位做 6 埠固定優先權仲裁"
            "（0 DP、1 PTP、2 ACK、3 LS、4 PAUSE、5 Bridge），`u_vlan_add` 依 `tuser` 插入 VLAN。"
        ),
        "default": "DP 間隔・MAC 逾時・統計",
        "modes": {"u_vlan_add": "VLAN_DISABLE = 0（插入 VLAN）"},
        "details": [
            {"title": "VLAN 插入", "slug": "vlan", "file": "eth_pkt_vlan",
             "text": "每個來源用自己的 `tuser`（17 bit：`{插入, TCI}`）決定要不要帶 VLAN；`u_vlan_add`（`axis_insert`）在封包"
                     "第一拍鎖住這個決定，在 byte 12（兩個 MAC 位址之後）插入 `81 00` 與 TCI，之後的 byte 全部往後移 4 byte。"
                     "插入點落在第幾拍由 `HOST_WIDTH` 決定，所以 64 bit 與 512 bit 走不同的狀態；原最後一拍放不下時多送一拍。"},
        ],
    },

    "tx_stream_buffer": {
        "intro": (
            "每個 SIF TX 一份。`u_axis_tx_buffer` 是雙時脈 FIFO（HIF → SIF），本層邏輯依寫入端水位判斷 almost full / "
            "almost empty：第一次到 almost full 時設 `afull_seen` 開始輸出（預填），並以遲滯產生 pause 請求。"
        ),
        "default": "門檻・預填・pause 遲滯<br/>afull_seen",
    },

    "sensor_tx_pkt_proc": {
        "intro": "整個 HSB 一份。每個 host 埠去掉 54 byte header 與 4 byte ICRC，再依 BTH dest QP[8:1] 分給對應的 SIF TX。",
        "default": "demux<br/>QP[8:1] == i + 1",
        "modes": {"gen_stx_pre_proc": "每個 host 埠 × NUM_HOST"},
    },
}


# Colour of a block by what the module does (first matching rule wins). The double frame, not
# the colour, says that a module has instances of its own.
CATEGORIES = [
    ("時間・同步・reset", "#fbe7d3", "#b5651d",
     r"^(ptp_\w+|dpll|moving_avg|\w*sync\w*|\w*cdc\w*|reset_\w+|edge_to_pulse|i2s_clk_gen)$"),
    ("周邊介面", "#ece4f7", "#6b4c9a",
     r"^(i2c\w*|spi\w*|uart\w*|i2s_\w+|imu|cam|ctrl_bus_evt_\w+|delayed_io_ctrl_fsm)$"),
    ("控制・暫存器（APB）", "#e6f3dc", "#4f7f2f",
     r"^(\w*apb\w*|glb_ctrl_top|sys_init|eeprom_info|ecb_rdwr_ctrl|reg_fifo)$"),
    ("緩衝・記憶體", "#dcf2ee", "#2f7d73",
     r"^(axis_buffer\w*|sc_fifo|dc_fifo_\w+|dp_ram|axis_reg)$"),
    ("測試・資料產生", "#f0f0f0", "#777777",
     r"^(data_gen|lfsr_hc|prbs_lfsr_hc|axis_checker)$"),
    ("封包資料路徑", "#dfeafa", "#3d5f8f", r".*"),
]


# Detail diagrams for library modules (drawn in blocks_detail.py). Modules without instances of
# their own get a page in lib/ because of these.
LIB_DETAILS = {
    "axis_reg": ("skid", "skid", "axis_reg_skid",
                 "一級 AXIS 暫存。`SKID = 1`（預設）時有兩格：輸出暫存 `r` 卡住時，上游在同一拍已經送出的 beat 由 `sr` 接住，"
                 "`tready` 下一拍才降下來，所以 `tready` 也是暫存器輸出，下游的 ready 不會一路組合傳到上游；`r` 送出時從 `sr` 補回，"
                 "輸出沒有空拍。`SKID = 0` 時只有一格，`tready` 直接由下游 ready 組合而成。"),
    "rrarb": ("grant 規則", "grant", "arb_lock",
              "上一拍的持有者 req 還在就繼續給它；不在且 `idle` 時才挑新的：round-robin 從 `ptr` 起找第一個 req（8 個一組分層搜尋），"
              "`ptr` 移到這次 grant 的下一個。何時算 `idle` 由使用端決定。"),
    "priority_arb": ("grant 規則", "grant", "arb_lock",
                     "與 `rrarb` 同樣的 lock 規則，挑新的時取 index 最小的 req。"),
    "axis_arb": ("封包仲裁", "arb", "axis_arb_pkt",
                 "每一路可選一級輸入暫存，`pkt_active` 讓仲裁器只在封包之間換人，選中的那一路經輸出 skid 暫存送出，並帶出來源 index。"),
    "axis_buffer": ("路徑與 WAIT2SEND", "path", "axis_buffer_path",
                    "寬度只在兩端轉換（輸入端放寬、輸出端縮窄），中間 FIFO 可單時脈或跨時脈；`WAIT2SEND` 用寫入與讀出兩端的封包計數判斷"
                    "FIFO 裡有沒有完整封包。"),
    "virtual_port": ("選段與閘控", "flow", "virtual_port_flow",
                     "從 packetizer 的每拍輸出挑出屬於自己的那一段寫進跨時脈 FIFO；輸出 `tvalid` 要等 FIFO 夠一包、下游正在取，"
                     "或已有 frame 結尾時才放行，所以 `dp_pkt_top` 取一包時不會斷流。"),
    "axis_remove": ("VLAN 移除", "vlan", "axis_remove_vlan",
                    "`rx_parser` 用它去掉 byte 12–15 的 VLAN tag：每個封包在第一拍決定要不要移除，之後的資料整體提前 4 byte，"
                    "原最後一拍放不下時多送一拍。插入的對應機制見 `eth_pkt` 的 VLAN 細節圖。"),
}
for _m, (_title, _slug, _file, _text) in LIB_DETAILS.items():
    NOTES.setdefault(_m, {}).setdefault("details", []).append(
        {"title": _title, "slug": _slug, "file": _file, "text": _text})

# What each module's own logic block does (shown on its page; "detail" = slug of the detail page
# that explains it). The block named by "default" is keyed "default".
LOGIC_DESC = {
    ("HOLOLINK_top", "default"): "頂層自己的 always / assign：`init_done` 閘控（初始化完成前擋住部分輸出）、裝置 MAC / IP 位址的組合，"
                                 "以及把各 SIF TX 的 pause 請求合併成每個 host 埠一個。",
    ("dp_pkt_top", "fsm"): "detail:fsm",
    ("dp_pkt_top", "stitch"): "detail:header",
    ("dp_pkt_top", "sts"): "每個 VP 一筆、89 bit 的**狀態 RAM**（分散式 RAM，`sts_ram[N_INPT]`，[L305–L330](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L305-L330)），記住這個 VP 送到哪裡了。"
                           "header FSM 在 IDLE 選出 VP 後，下一拍以 VP 編號讀出（`sts_ram_rden`）；在 STORE 把算好的下一個狀態寫回（`sts_ram_wren`）。"
                           "欄位見下表（讀出 `sts_ram_data` [L405–L413](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L405-L413)、寫回 `sts_ram_wrdata` [L415–L423](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L415-L423)）。"
                           "幾個關鍵：`vaddr` 以 128 byte page 為單位，是這個 VP 下一包要寫進 host buffer 的位置；"
                           "新 frame（bit 3 = 0）時 FSM 不用 `vaddr`，改從設定 RAM 算 buffer 起點；frame 結束送 metadata（imm 封包）時 `buf_ptr` 換到下一個 buffer、`frame_num` 加一。"
                           "reset 清 0，所以每個 VP 的第一包一定是新 frame。",
    ("dp_pkt_top", "crcram"): "每個 VP 一筆 32 bit 的 **frame CRC 中間值**（`crc_ram[N_INPT]`，[L332–L353](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L332-L353)）。"
                              "CRC 涵蓋整個 frame 的 payload，但 frame 被切成很多個封包、而且不同 VP 的封包交錯送出，所以每個 VP 的進度要存起來。"
                              "流程：header FSM 啟動一個封包時，`dp_pkt` 以 `crc_idx`（這個 VP）讀出存著的 CRC 當起始值——新 frame 時改用全 1"
                              "（`crc_in = is_new ? '1 : crc_ram_data`，[L1041](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1041)）；封包送完時 `dp_pkt` 回報 `crc_valid`，"
                              "把算到這一包為止的 CRC（`crc_out`）寫回同一格（[L816](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L816)、[L920](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L920)）。"
                              "frame 最後送 metadata 時讀出最終值，與暫存器 `dp_pkt_crc_xor` 做 XOR 成 `frame_crc`（[L1015](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1015)），放進 metadata 讓 host 檢查資料完整。",
    ("dp_pkt_top", "ethram"): "每個 VP 一筆的 **Ethernet / IPv4 / UDP 標頭快取**（`eth_ram[N_INPT]`，[L355–L378](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L355-L378)），欄位見下表（[L530–L540](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L530-L540)）。"
                              "目的 MAC、IP、UDP 埠與 VLAN 是設定 RAM 的內容，IPv4 header checksum 則要經過 7 級加法樹才算得出來（[L1188](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L1188)）；"
                              "每一包都重讀、重算會拉長封包之間的空檔。所以 header FSM 只在 frame 第一包把整段設定讀完、算好 checksum，"
                              "在 CALC 狀態的 `fsm_cnt` = 17 那拍寫進 Eth RAM（[L921](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L921)）；同一個 frame 的中間封包只讀前 7 個設定 word，"
                              "MAC / IP / UDP / checksum / VLAN 直接從這裡讀出（FSM 不在 IDLE 時持續讀，[L926](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L926)）。"
                              "例外：單包模式（`md_disable`）送 imm 封包時保留舊的 checksum，避免重算。",
    ("packetizer_top", "fsm"): "detail:prog",
    ("packetizer_top", "rx"): "接收 SIF 的 beat：偵測 frame 的第一拍（SOF）、追蹤 `pkt_active` 與 `last_buf`（已進入 VP 的 frame 結尾數），"
                              "VP FIFO 快滿時拉低 `pack_tready` 停止讀入。",
    ("packetizer", "hist"): "detail:prog",
    ("packetizer", "ram"): "detail:prog",
    ("virtual_port", "wr"): "detail:flow",
    ("virtual_port", "gate"): "detail:flow",
    ("rx_parser", "cls"): "從封包開頭（`axis_to_vec` 取前 58 byte）抽出 Ethernet、VLAN、IPv4、UDP、BTH 欄位，計算 IPv4 header checksum，"
                          "把封包分類成 `is_stx`（感測器 TX）、`is_ls`（控制）、`is_ptp`、`is_btx`（bridge）等旗標，寫進 metadata FIFO。",
    ("rx_parser", "rd"): "讀出控制：metadata FIFO 有資料（`hdr_ready`）時讀一筆（`hdr_rden`），依分類把資料 FIFO 的封包送往對應的出口"
                         "（`rx_ls_parser`、PTP、`sensor_tx_pkt_proc`、bridge、`eth_pkt`）。",
    ("rx_parser", "default"): "本模組的暫存器讀寫與統計計數器（各類封包數、錯誤數等）。",
    ("eth_pkt", "default"): "Data Plane 封包間隔控制、MAC 逾時偵測與統計計數。",
    ("tx_stream_buffer", "default"): "緩衝門檻、預填與 pause 遲滯：FIFO 高於門檻時發出 pause 請求，低於下限才解除（`afull_seen`）。",
    ("sensor_tx_pkt_proc", "default"): "依 BTH 的目的 QP 分流：`QP[8:1] == i + 1` 的封包送往第 i 個感測器 TX。",
}



# Explanations of each module's own always / assign logic (the yellow hexagon) for modules
# whose logic is not split into named blocks: shown at the top of <module>-logic.md.
LOGIC_DESC.update({
    ('apb_ff', "default"): '把暫存一拍的 APB 請求（`apb_m2s_q`）逐欄位接到輸出 `o_apb_m2s`：`psel`、`penable`、`paddr`、`pwdata`、`pwrite` 都晚一拍送出，用來切斷 APB 匯流排上的長組合路徑。回應方向（`s2m`）在暫存器那段處理，這裡只做請求側的輸出接線。',
    ('apb_intc_top', "default"): '兩件事。(1) APB 逾時看門狗：`penable` 拉起後 `err_wd_cnt` 每拍加一，數到 256（`err_wd_cnt[8]`）時 `apb_timeout` 成立並停止計數；這個旗標送到每一個 `apb_switch`，讓卡住的存取以錯誤結束，不會把整條 APB 鎖死。請求結束後計數清零。(2) 外部 APB 埠的打包：把 `N_EXT_APB` 個外接從端的 `psel` 拉成輸出向量 `o_apb_psel`，並把外部送回的 `pready`、`prdata`、`pserr` 組回內部的 `apb_s2m_ext` 結構；沒有外接埠的設定下 `o_apb_psel` 固定為 0。',
    ('apb_switch', "default"): 'APB 一對多（以及可選的多對一）交換。目標從端由位址高位決定：`apb_sidx = paddr[W_OFSET+W_SW-1:W_OFSET]`，超出 `N_SPORT` 時不選任何從端；送給從端的 `paddr` 只保留低 `W_OFSET` 位。有多個主端時由 `rrarb_inst` 輪流授權（`apb_midx`），單主端時固定為 0。暫存版本的狀態機：IDLE 看到授權的 `psel` 就鎖存位址與資料並選中從端 → REQUESTED 拉 `penable` 等 `pready`（或逾時 / 主端放棄）→ 清掉輸出 → DELAY 等 10 拍再回 IDLE（讓同一主端有時間排下一筆，維持仲裁）。回應方向把選中從端的 `pready` / `prdata` / `pserr` 送回；`i_apb_timeout` 時強制回 `pready`、`pserr` 與讀值 `0xBADADD12`。',
    ('arp_ping_pkt_proc', "default"): '把裝置 MAC 位址 `i_dev_mac_addr` 逐 host 埠打一拍成 `dev_mac_addr`，給 ARP / ICMP 回覆封包的 header 使用（回覆封包的來源 MAC 就是本裝置的 MAC）。打一拍是為了切斷從暫存器到 header 組裝的長路徑。其餘的封包判斷與回覆邏輯在本模組的子模組中。',
    ('axis_arb', "default"): '`pkt_active` 記住「目前得到授權的輸入正在送一個封包」：授權輸入（`gnt_idx`）有 `tvalid` 就設 1，看到同一輸入的 `tlast` 就清 0。這個旗標送回仲裁器（rrarb / priority_arb）當 idle 的反相，讓授權在封包中途不會被換掉——仲裁以封包為單位，而不是以 beat 為單位。',
    ('axis_buffer', "default"): '這段是 axis_buffer 的封包計數與延遲控制。(1) `gbx_axis_tkcnt` 把 gearbox 輸出的 `tkeep` 轉成「最後一個有效 byte 的索引」，跟資料一起存進 FIFO；讀出端再把 `reg_axis_tkcnt` 還原成連續的 `reg_axis_tkeep`（索引以下全 1）——FIFO 裡只存索引，省寬度。(2) 寫入端每寫完一個封包，封包計數（Gray code）`in_pkt_cnt_gray` 打一拍成 `in_pkt_cnt_gray_r` 送到 `u_pkt_cnt_sync` 跨到讀出端；讀出端比較同步後的計數與自己的 `out_pkt_cnt_gray_nxt`，不同就表示有完整封包可讀（`packet_available`），所以輸出一律是整包。(3) `wait_latency` / `latency_cnt`：FIFO 空或剛送完一包時進入等待，計數到 `LATENCY_CNT` 才再開始讀；之後的封包用 `latency_buffer` 存下的偏移（`latency_offset_out`）接續，讓封包之間保持固定延遲。',
    ('axis_buffer_tx', "default"): 'TX 方向的封包緩衝控制（與 axis_buffer 類似但較簡化）。(1) `gbx_axis_tkcnt` 把 `tkeep` 壓成最後有效 byte 的索引存進 FIFO，讀出時 `reg_axis_tkeep` 還原。(2) 寫入端每寫完一個封包（FIFO 寫入的最後一拍）送一個 `in_pkt_done` 脈衝到讀出端；讀出端以 `pkt_cnt` 記錄 FIFO 中的完整封包數（收到加一、送完減一）。(3) `WAIT2SEND` 模式下只有 `pkt_cnt` 大於 0（或這拍剛收到一包）時 `clear_to_send` 才成立，確保整包到齊才送出，避免送到一半斷流；不啟用時永遠可送。`cdc_tvalid_hold` 在下游沒接受時把 `tvalid` 保持到下一拍。',
    ('axis_checker', "default"): '逐封包計算 byte 數：每個成交的 beat（`tvalid && tready`）把 `tkeep` 裡 1 的個數加進 `byte_count`，遇到 `tlast` 時清為 0 重新開始。`byte_count_nxt` 是加上本拍之後的值，供檢查邏輯在 `tlast` 那拍比對封包長度。只用在模擬 / 除錯檢查。',
    ('axis_drop_tail', "default"): '把每個封包最後 `DROP_BYTES` 個 byte（例如 FCS）去掉。資料先經 `DROP_CYCLES` 級管線延遲（`reg_axis_*`），等到看到輸入的 `tlast` 時就知道尾端在哪：用輸入 `tkeep` 右移 `DROP_MOD` 算出新的最後一拍 `tkeep`（`tkeep_calc`），並由 `tlast_seen` 的移位樣式決定輸出 `tlast` 提早落在哪一拍。若要去掉的 byte 剛好佔滿一整拍（`drop_full_cycle`），那一拍的 `tvalid` 被拿掉，`tlast` 移到前一拍並改用 `tkeep_remaining`。前一包的 `tlast` 還在管線裡時又來新包的 `tlast`，就先記成 `tlast_pending` / `tkeep_pending`，等前一包離開再處理，所以背對背的短封包也正確。',
    ('axis_ftr', "default"): '決定要附加在封包尾端的 footer 位元組怎麼對齊。最後一個 beat（`tlast`）且 `i_ftr_en` 時，footer 依該 beat 已用的 byte 數 `idx` 左移 `idx×8` bit，接在資料後面；若同一 beat 放不下，狀態機進 `APPEND_FTR`，下一拍再把剩下的部分右移 `r_idx×8` bit 送出（多出一個 beat）。',
    ('axis_hdr', "default"): '在封包前面插入 header 的控制。封包第一拍（`i_axis_rx_tvalid && !is_packet`）時把 `i_hdr` 鎖進 `hdr`，並把 `is_packet` 設起來直到該包的 `tlast` 被接受；`r_axis_tuser` 在 FSM 啟動時取第一拍的 `tuser`。`append_state` 在下游 ready 時前進，`cnt` 計算目前送到 header 的第幾拍（回 IDLE 時清 0）。因為 header 讓資料往後錯位，原封包的 `tlast` 可能落在多出來的一拍：在非 HDR / IDLE 狀態看到輸入 `tlast` 就設 `tlast_flag`，並把錯位後的最後一拍 `tkeep`（`tkeep_final` 的上半）存在 `r_tkeep`，供多出的尾拍使用。',
    ('axis_insert', "default"): '在封包的固定位置（`BIT_OFFSET`）插入 `i_insert_data`。上一拍資料存在 `r_axis_tdata`，輸出每拍依 `data_state` 選一種拼法：`S_DATA` 原樣通過；`S_DATA_INSERT` 是插入點所在的那拍（插入值的前段接在原資料前 `BIT_OFFSET` bit 之後）；插入值很長時 `S_INSERT_FULL` 送整拍插入值、`S_INSERT_LAST` 送插入值的尾段接新資料；之後原資料整體往後錯位，用 `S_REG_DATA`（本拍低位接上拍高位）拼接；插入值完全落在一拍內時用 `S_DATA_INSERT_DATA`（原資料-插入值-原資料）。未致能（`effective_enable` 為 0）時整包原樣通過。',
    ('axis_mask', "default"): '對封包開頭的前 `MASK_CYCLES` 拍套用遮罩：`STATE_MASK` 時每拍把 `i_mask` 的第 `cnt` 段依參數 `OP` 做 OR / AND / XOR 到 `tdata`，`cnt` 每拍加一；數完後（封包還沒結束）進 `STATE_SEND` 原樣通過，看到 `tlast` 回 `STATE_MASK` 並把 `cnt` 清 0，等下一個封包。`i_mask_en` 為 0 時完全不改資料。常用來改寫 header 欄位（例如把某些位元強制成固定值）。',
    ('axis_reg', "default"): 'AXI-Stream 暫存級，`SKID` 參數決定是否帶 skid buffer。`load`（下游 ready 或輸出暫存器是空的）時把輸入載入輸出暫存器 `r_axis_*`；下游不 ready 而上游又送來一拍時，若有 skid，就把這一拍存進 `sr_axis_*`、`skid` 設 1、對上游的 ready 拉低；之後一能載入就先送 skid 裡的那拍。如此 ready 在上下游間也被打斷一拍，時序路徑不會穿過整條管線，又不丟資料。細節圖見 [skid buffer](@/lib/axis_reg-skid.md)。',
    ('axis_remove', "default"): '從封包固定位置（`BIT_OFFSET`）移除 `REMOVE_WIDTH` bit（例如 VLAN tag）。輸入資料經 `R_CYCLES` 級暫存（`r_axis_tdata[]`），輸出每拍依 `data_state` 拼接：移除點之前原樣（`S_REG_FILL`），移除點所在那拍把前段接上後段（`S_REG_FIRST`，封裝型用 `S_REG_FIRST_ENCAP`），之後每拍都是「本拍低位 + 上拍高位」往前補齊（`S_REG_STEADY`），封包結束時可能少一拍（`S_REG_LAST` / `S_REG_EMPTY`）。被移除的內容存在 `r_removed_data` 輸出成 `o_removed_data`（例如取出的 VLAN TCI），未致能時清 0。',
    ('axis_to_vec', "default"): '把一個 AXI-Stream 封包收成一個寬向量。第 `cnt` 拍的資料寫進 `data_buffer[cnt]`，`byte_cnt` 累加 `tkeep` 的 1 數。狀態機：`A2V_IDLE` 收資料；收滿 `D_CYCLES` 拍或看到 `tlast` 時，向量完成並拉 `o_valid`——`A2V_WAIT`（滿了但封包還沒完）或 `A2V_HOLD`（封包結束，等使用端）；使用端處理完回 `i_done` 後清除 buffer 回 IDLE；若使用端在封包還沒結束時就 done，進 `A2V_DONE` 丟掉其餘 beat 直到 `tlast`。封包短到第一拍就是 `tlast` 且 `i_done` 已成立時走 `early_pkt` 捷徑。`o_busy` 表示向量還沒被消化。',
    ('bootp', "default"): '開機時主動宣告自己、並取得 IP 位址。狀態機：`i_init` 後進 BOOTP_REQ，觸發 `bootp_to_axis`（以及帶廠商資訊的 `bootp_vend_to_axis`）送出一個 BOOTP request，依序對每個 host 埠各送一次（`out_host_idx` 輪流）；BOOTP_WAIT 等送完；所有埠都送過後在 BOOTP_RPT 等待，直到 PTP 同步事件（`ptp_sync_vld`，約每秒一次）才再送一輪，同時 `psn` 加一——所以 BOOTP request 也充當週期性的廣播宣告。request 內容（`axis_data`）包含裝置 MAC、目前 IP、每個埠的封包計數 `pkt_cnt` 等。IP 位址 `ciaddr` 的來源：收到 BOOTP reply（opcode 2）時採用 reply 中的 ciaddr；或 EEPROM 讀到有效 IP 時（上升沿），各埠取 EEPROM IP 加上埠號。輸出的 host MAC / IP 固定為全 1（廣播），UDP port 固定 12267 / 12268，payload 長度固定 0x12C。',
    ('bridge_pkt_proc', "default"): 'bridge 模式的本層邏輯，分四部分。(1) host 端目的地查詢：每個 host 埠封包第一拍時發 `mac_req`，把目的 MAC 送 CAM 查詢（`o_mac_addr`）；CAM 回應前若封包已結束（或是單拍封包）就拉低 `hif_axis_tready` 反壓，等回應（`i_dest_val` 上升）才放行。查到的 `dest_info` 若是廣播，只有 `ctrl_reg[0]` 中該埠允許廣播時才送，否則清 0（丟棄）。(2) 輸出仲裁：sensor 與 host 兩組 rrarb 的授權合成 `gnt_idx`（host 優先覆蓋），`sif_tx_busy` / `hif_tx_busy` 記錄各輸出埠是否正在被一個封包佔用，封包結束（`tx_eop`）時清除；host buffer 讀出時用 `dest_buf_rd_active` 從 `dest_buffer` 取出該包的目的地。(3) PTP 駐留時間（transparent clock）：host 側在收到 Sync 時開始計時 `hif_res_time`，SIF 送出 PTP 封包時停止，乘上 `default_inc` 得到 `hif_correction_val`；SIF 側 `sif_res_time` 對 Delay_Req 做相同處理，結果用來修正 PTP 的 correctionField。(4) `r_sif_gnt` 把 SIF 授權延遲 `IS_PTP_DEL` 拍，對齊 `ptp_del_req_buffer` 的判斷結果；狀態暫存器目前固定為 0。',
    ('cam', "default"): '小型 CAM（內容定址記憶體）。查詢是組合邏輯：逐一比對每個有效項目（`VALID_IDX` 位元為 1）的 key 與 `i_key`，命中就給出 `match_val` 與項目編號 `match_idx`（多個命中時取最後一個）；結果打一拍後輸出成 `o_data_val` 與 `o_data`。寫入（`i_wr`）也打一拍：若找得到空位（`empty_val`）且 key 不存在（`!match_val_reg`），把 `{valid, data, key}` 寫進空位；key 已存在就不寫（不更新）。`i_del` 且命中時把該項目清 0。容量由 `DEPTH` 決定，滿了之後新的 key 不會被寫入。',
    ('cdc_reset_handshake', "default"): '讓跨時脈元件的兩端都確定對方已離開 reset 才開始動作的四步握手。目的端離開 reset 後、看不到來源端 ready 時先送 `dest_ack`；來源端（經同步）看到 ack 就送 `src_ready`；目的端看到 `src_ready` 時設 `dest_ready`（= `o_dst_init_done`）並收回 ack；來源端看到 `dest_ready` 後收回 `src_ready`，並得到自己的 init_done。`src_gate` / `dest_gate` 確保每個步驟只做一次。FIFO、pulse_sync 等用它避免一端還在 reset 時另一端就開始寫或讀。',
    ('ctrl_bus_evt_fsm', "default"): '事件觸發的 APB 指令序列器：某個事件發生時，自動執行預先寫在 `u_config_ram` 裡的一段 APB 讀寫程式。(1) 事件排程：事件向量先進 `u_reg_fifo`；取出一筆後交給 `u_priority_arb` 依優先權逐一授權，`mask` 累積已服務的事件，全部服務完（且 FSM 閒置）才彈出 FIFO。(2) 指令執行（`evt_state`）：SET_ADDR 以事件編號為位址讀 RAM，得到這個事件程式的起始指標（LD_PTR / JUMP）；LD_CMD 讀一個命令字，其中每 2 bit 是一條指令的 opcode（最多 16 條為一組，`seq` 計數）；每條指令依序讀 APB 位址（LD_ADDR，位址全 1 表示程式結束 → APB_DONE）、資料（LD_DATA）、遮罩（LD_MASK），再發 APB 存取（APB_WAIT 等 `pready`）。opcode 有 WRITE（寫入）、READ（讀回並保存）、POLL（反覆讀，直到 `讀值 & 遮罩 == 資料` 才往下，`cnt` 控制重試）與 NOP。(3) 逾時：FSM 不在 IDLE 的時間超過 `i_timeout` 拍就中止回 IDLE，並記下是哪個事件逾時（`evt_vec_timeout`）；APB 回 `pserr` 時同樣中止並報 `o_error`。',
    ('ctrl_bus_evt_int', "default"): '把外部事件訊號（GPIO 等）轉成送給 host 的中斷封包。`evt_vec_sync` 是經過 glitch filter 同步後的事件向量；每個 bit 依設定只偵測上升沿、下降沿或兩者（`rising_mask` / `falling_mask`），偵測到時拉一拍 `int_det` 並把 `int_active` 設起——在軟體清除（`clear_event_mask` 的上升沿）之前同一個 bit 不會重複觸發。有任何事件且 FIFO 未滿就把事件向量寫進 `u_ctrl_evt_fifo`；`int_det & apb_interrupt_en` 另外送給 APB 中斷。讀出狀態機：FIFO 不空時讀一筆（IDLE → TRIG），觸發 `int_to_axis` 送出一個 18 byte 的事件封包，依序對每個 host 埠各送一次（XFER 等送完再換下一埠），全部送完回 IDLE。',
    ('data_gen', "default"): '測試資料產生器的狀態機（`i_sif_clk`）。IDLE：在 PPS 同步模式下等 `pps` 且已致能才開始，否則等致能位元的上升沿。GEN_DATA：用 `output_div_cnt` 累加 `output_div` 做速率分頻——累加器最高位翻轉（`div_msb != div_msb_r`）時才送一拍（`output_ena`），每送一拍 `data_gen_counter` 加 `W_KEEP` byte；計數達 `data_gen_size` 且非連續模式時送 `tlast` 進 DONE；致能被關掉時也立即送 `tlast` 收尾。DONE 等下游接受後回 IDLE。PRBS 模式下 `crc`（31 bit LFSR，種子 `prbs_seed`，在致能上升沿載入）每送一拍前進一次，輸出取 `crc_next` 的反相當資料；`tkeep` 在送資料時全 1，`tuser` 固定 0。',
    ('data_sync', "default"): '每一個 bit 一條 `SYNC_DEPTH` 級的移位暫存器（`filter_pipe`），輸出取最後一級：標準的多級正反器同步器，給慢變化的單 bit 準靜態訊號跨時脈用。依參數有同步 reset 與非同步 reset 兩種寫法，reset 值是 `RESET_VALUE`。多 bit 匯流排用這個同步時各 bit 可能在不同拍到達，只適合彼此獨立的 bit。',
    ('dc_fifo_generic', "default"): '雙時脈 FIFO 的指標與旗標邏輯。寫入端：`wr_en = wr & ~full`（且 init_done）時寫 `lut_mem[wr_ptr]`，二進位指標 `wr_bin` 與 Gray 指標 `wr_gray` 同時前進；讀出端同理，`rd_en` 時讀出 `dout`，下一拍 `dval`。Gray 指標經 `wr_ptr_sync_inst` / `rd_ptr_sync_inst` 同步到對方時脈，再以 XOR 還原成二進位（`rd_bin_wrsync`、`wr_bin_rdsync`）算出各自看到的數量 `wrcount` / `rdcount`。`full` / `afull` / `empty` / `aempty` 都是暫存器輸出，用「下一拍的數量」加上本拍是否還在讀寫提前算好；因為對方指標是同步過來的舊值，旗標偏保守（可能晚幾拍才解除），但不會溢位或讀空。`over` / `under` 標出在滿 / 空時的寫入 / 讀取請求。reset 有同步與非同步兩種寫法。',
    ('dp_pkt', "default"): 'dp_pkt 的封包長度控制與 CRC 接力。(1) 每次 `i_pkt_len_en`（header FSM 決定好要送哪個 VP、送多長）時鎖存授權輸入 `gnt_idx` 與 `pkt_len`，`pkt_active` 拉起，開始從該輸入搬資料；`pkt_cnt` 每拍加一，數到 `pkt_len` 就結束這個封包。(2) 來源資料比預定長度早結束（輸入 `tlast` 先到）時，剩下的拍數用 padding 補滿（`pkt_pad`，不再對上游 ready），並記下 `sif_tlast` 給上層、`unsync` 與補了幾拍（`unsync_cnt`），表示這個 frame 與封包邊界沒對齊。(3) CRC 是跨封包接力計算的：開始一個封包時先載入上次存下的該 VP CRC（`i_crc`，`crc_ld` 延遲兩拍等索引就緒），之後每個非 padding 的有效 beat 用 `frame_crc_inst` 前進；`o_crc` / `o_crc_idx` / `o_crc_valid` 把結果寫回該 VP 的狀態，供下一個封包接續。',
    ('dp_pkt_hdr', "default"): '把封包 header 以 AXI-Stream 送出（header 在資料之前）。依 `i_header_type` 選擇 header 內容與長度：`000` RoCE header；`?01` CoE header；`010` metadata + 立即值（`i_wr_imm`）+ RoCE header；`?11` metadata + CoE header；`100` 立即值 + RoCE header（WRITE with IMM）。每種型式有固定的拍數（`HDR_xx_CYCLES`）與最後一拍 `tkeep`（`HDR_xx_TKEEP`）。`i_trigger` 上升沿啟動：AXI_SEND 每拍送 `hdr` 的第 `cnt` 段，下游 ready 才前進，`is_last` 依型式判斷倒數第二拍以便下一拍拉 `tlast`；AXI_LAST 送完回 IDLE。`tuser` 在觸發時取 `i_tuser`，整個 header 期間保持。',
    ('dp_pkt_ts', "default"): 'PTP 時間戳的收集與分配。多個來源的時間戳先排進 `u_reg_fifo`；FIFO 不空時取出一筆，把它的請求位元（`req`）交給 `u_priority_arb`，依優先權逐一服務：每次授權（`gnt`）就把時間戳寫進 `u_dp_ram` 中該輸入的位置（`ram_wr_addr = gnt_idx`）並清掉該請求，全部服務完才彈出 FIFO。RAM 每個輸入有兩格（ping-pong）：`wr_ptr[j]` 每寫一次前進，讀取端（`i_ram_rd`、`i_ptp_sel` 指定輸入）用 `rd_ptr[j]` 前進，兩個指標的最低位（`lsb_wr` / `lsb_rd`）組成 RAM 位址，讓寫入與讀出可以交錯而不覆蓋。',
    ('dp_ram', "default"): '雙埠 RAM 的行為模型，依參數選三種記憶體樣式（`lut_mem` 分散式、`blk_mem` block RAM、`mem` 一般）與兩種結構：TDP（真雙埠，A、B 各自時脈、各自可寫）或 SDP（簡單雙埠，A 寫、B 讀，同用 `clk_a`）。每個埠在 `en` 時讀出（read-first：同拍寫入時讀到舊值），寫入由 `we` 控制；讀出延遲一拍（`rd_data_*` 暫存）。',
    ('dpll', "default"): '數位 PLL 的迴路濾波器（PI 控制器）。輸入是相位誤差 `i_pd`；比例路徑把誤差算術右移 `cfg_gain_1` 位（`g1_pd`），積分路徑右移 `cfg_gain_2` 位後累加到 `acc_g2_pd`。兩者相加成頻率調整量 `o_fa`（比例 + 積分），在 `i_pd_vld` 後兩拍輸出並拉 `o_fa_vld`。`cfg_gain_x_en` 為 0 時對應路徑輸出 0（關閉積分時累加器也被清 0）。增益是 2 的冪次，用移位實作，不需乘法器。',
    ('ecb_rdwr_ctrl', "default"): 'ECB（Ethernet Control Bus）命令的解碼與執行：host 用 UDP（或 RoCE WRITE）封包送來「APB 位址 + 資料」對，FPGA 逐對執行 APB 讀寫，再回一個回應封包。(1) header 解碼（DCD_HDR）：逐 byte 計數，取出 host 的 MAC（byte 6–11）、IP（26–29）、UDP port（34–37，ECB 與 RoCE 兩種情況下 host / device 的 port 方向相反）、UDP 長度（38–39），以及 ECB 命令、旗標、序號（一般 ECB 在 byte 42–45，RoCE 封裝在 54–57，因為前面多了 BTH）。由 UDP 長度扣掉 header 算出這個封包帶幾對位址 / 資料（`total_pairs`）。(2) DCD_CHK_HDR 檢查命令與序號：序號不連續或命令不合法時不執行，直接回錯誤回應（DCD_FLUSH 丟掉其餘資料）；正確則記下序號。(3) DCD_DATA 每 8 byte 取一對：前 4 byte 是 `cmd_addr`、後 4 byte 是寫入資料 `cmd_dout`；DCD_WAIT 透過 `u_apb_ctrl_sync` 發 `apb_send_cmd` 跨到 APB 時脈執行，等 `apb_cmd_done` 回來；DCD_WAIT_STATUS 看是否出錯，若是區塊命令（`ecb_block`）且還有下一對就繼續，否則觸發回應。(4) 回應：`ecb_to_axis_roce_hdr`（RoCE 時）與 `ecb_to_axis_rdresp` 組出回應封包，讀命令帶回讀到的資料 `cmd_rddata`；APB 的讀值也經 `u_axis_buffer` 暫存。輸出的 host MAC / IP / port 與 `o_pld_len` 用來填回應封包的 header。',
    ('eeprom_info', "default"): '開機時透過 I2C 從板上 EEPROM 讀出板資訊。讀取期間（`state != SEQ_DONE`）APB 主端由本模組的 `eth_apb_m2s` 控制，讀完才交還給系統（`sys_apb_m2s`）。每次 APB 讀回成功（`penable && pready`）時，依目前讀到的 EEPROM byte 位置 `byte_cntr` 把資料（小端序，逐 byte 反轉）放進對應欄位：0x14–0x27 是 `board_version`（20 byte），0x3C 是 `ip_addr`，0x40 的值等於 0x17 時 `ip_addr_vld` 才成立，0x44–0x49 是 `mac_addr`，0x4A–0x50 是 `board_sn`。未讀到前各欄位用 reset 預設值（例如 MAC `CA:FE:C0:FF:EE:00`）。`eeprom_crc_err` 在 EEPROM 內容的 CRC 檢查不為 0 時成立。',
    ('i2c', "default"): 'I2C 位元組層控制器（一次一個 byte）。時脈：`clk_div_cnt` 分頻產生 `tick`，每個 I2C 位元分成四相（`pcnt` 0–3），SCL 在第 1、3 相改變，SDA 在 tick 時更新，所以 SDA 永遠在 SCL 為低時切換。狀態機 IDLE 依命令（`start` / `read` / `write` / `stop`）進 START、RESTART（已在 busy 中又要 start）、WRITE、READ 或 STOP；WRITE / READ 以 `idx` 從第 7 位數到第 0 位，每位元四相，讀取時在每位元取樣 `sda_i` 存入 `dout_r`；之後進 ACK（讀取時可選 ACK_STRETCH 延長）——寫入時取樣從端的 ACK 成 `ack_out`，讀取時送出 `ack_in`。從端拉住 SCL（clock stretching，`scl_oen && !scl_i`）時分頻計數暫停。`timeout_cnt` 在 SDA / SCL 被拉低或 busy 時累加，達到 `i2c_scl_timeout` 就設 arbitration lost（`al`），立即回 IDLE。',
    ('i2c_ctrl_fsm', "default"): 'I2C 交易層：把軟體寫在 data buffer 裡的一筆交易（裝置位址、要寫的 byte 數、要讀的 byte 數）拆成一連串 byte 命令交給 `i2c_ctrl_byte_inst`。`ctrl_reg[0][0]` 且 `i_start` 時開始：先送裝置位址（10 bit 位址多一個 `I2C_10b_DEV_ADDR`），寫 `num_wr_bytes` 個 byte；若還要讀，送 repeated start + 位址（`I2C_RS_DEV_ADDR`），再讀 `num_rd_bytes` 個 byte，最後一個讀取 byte 回 NACK（`ack_in`）並送 STOP。狀態只在 byte 層回報完成（`ack_rise`）時前進；寫入時從端 NACK 進 `I2C_PERI_NACK` 記錄錯誤並結束，arbitration lost 直接到 DONE。可連續做 `num_trans` 筆交易。讀回的 byte 依位址低 2 位寫進 32 bit 字的對應 byte（`db_wr_data`）；交易進行中 data buffer 由本 FSM 使用，閒置時才給 APB 讀寫。`o_busy` 同時放在狀態暫存器 bit 0。',
    ('m_apb_reg', "default"): 'APB 主端序列器：啟動後依序發出 `N_REG` 筆 APB 存取（位址 / 資料 / 讀寫取自 `i_addr`、`i_data`、`i_wren` 陣列）。啟動條件 `init_en`：上電後倒數 `N_DELAY` 拍自動觸發（`i_init_en` 為 0 時），或 `i_init` 上升沿手動觸發。狀態機 IDLE → SEQ_START（拉 `psel`，下一拍 `penable`，等 `pready`）→ 記下這筆的位址與讀回值（`reg_addr` / `reg_rdbk`）→ SEQ_WAIT 等 `N_DELAY` 拍 → 下一筆；最後一筆完成時回 IDLE 並拉 `o_done`。`o_err` 記錄回應中的 `pserr`。用在 `sys_init` 開機時寫一串初始暫存器。',
    ('moving_avg', "default"): '2^N 點滑動平均（N = `i_cfg_avg_fact`）。每個輸入樣本先加進累加和 `data_sum_r`，同時寫進延遲 FIFO `dly_buffer`。收滿 2^N 個樣本後（`is_cnt`）每來一個新樣本：SUM 狀態讀出 FIFO 最舊的樣本，AVG 狀態把它取負放進 `data_reg`（下一拍從和中扣掉），並輸出 `avg_data = data_sum_r >> N`；SUB 狀態結束這一輪。改變 N 時清空和與 FIFO 重新累積；N = 0 時直接輸出輸入值。',
    ('odd_even_gen', "default"): '只有兩行接線：把輸入的 `sel`（目前是奇數還是偶數行）與 `bypass` 放進延遲管線的第 0 級（`selq[0]`、`bq[0]`），後面的級數在 generate 迴圈裡逐拍往後推，讓這兩個控制訊號與資料的管線延遲對齊。',
    ('packetizer_static', "default"): '固定樣式（static pattern）的 packetizer。`pattern_select` 經 `fixed_pattern_map()` 查表，得到該樣式的參數：需要的列數、每列是否讀取新輸入的 `pattern_ld_arr`、最大列號 `pattern_max_addr`、延遲 `pattern_latency`；樣式不在 `ENABLED_PATTERNS` 或查無此樣式時 `pattern_supported` 為 0。輸入資料在 `adv_pipe`（有資料且未被 stall，或處於 wait）時推進 `NUM_CYCLES` 級的歷史管線 `din_pipe`，`sort_dout` 依樣式從這些歷史拍中挑出位元組重新排列（bypass 時樣式 0 = 不排列）。`din_valid` / `din_tlast` / `pattern_cycle` 各延遲兩拍與排序結果對齊，`vp_ctrl` 標出這一拍要寫到哪個虛擬埠（第 0 個，或 `duplicate` 時全部）。與可程式版的差別：樣式寫死在 RTL，不用 RAM。',
    ('pause_gen', "default"): '產生 Ethernet PAUSE 訊框的控制。`i_start` 上升時（且目前不忙）IDLE → LOAD → CNT_QUANTA：`en_pause` 拉起，由 `pause_to_axis` 送出 PAUSE 封包，並倒數 pause quanta，數完到 DONE。`i_start` 下降沿時進 RESUME_TRAFFIC：再送一次（quanta = 0 的）PAUSE 讓對方立即恢復傳送。另外統計每秒送了幾次 PAUSE：`heartbeat`（每秒一次的脈衝）經三級同步，上升沿時把 `pause_cnt` 存到 `pause_per_sec_cnt` 並歸零；每次離開 IDLE 就加一。',
    ('priority_arb', "default"): '固定優先權仲裁加上鎖定：`out` 是 `req` 的 find-first（最低位優先）。上一拍的授權 `gnt_d1` 若仍在請求，或 `STICKY_EN` 時匯流排不是 idle，就鎖住沿用 `gnt_d1`；不鎖且非 idle 時輸出 0（等目前封包結束）；idle 時才給新的最高優先請求。換句話說：封包進行中不換人，封包之間才重新比優先權。',
    ('ptp_calc', "default"): 'PTP 的 offset 與路徑延遲計算，兩個獨立的狀態機。共同前處理：`dly_asymm` = 設定的非對稱延遲 + IP 內部非對稱；`sync_cf` = Sync 與 Follow_Up 的 correctionField 相加；`dly_cf` 同理。每個時間戳 `{sec, ns}` 都先換算成以奈秒為單位的定點數（`*_TS*_MULTI` 狀態用多拍乘法器，等 `sync_timer_done` / `dly_timer_done`）。Sync 路徑：`i_sync_ld` 時取 t1（master 送出）、t2（本地收到），算 `t1 − t2`，加上 correctionField 得 `ofm_no_dly`，再加非對稱修正，最後加上平均路徑延遲 `mean_dly_avg`，輸出 offset `o_ofm`（給 DPLL 當相位誤差）。Delay 路徑：E2E 模式下 t1/t2 是 Delay_Req 的兩端時間，差值加 CF 成 `dly_sm`，另一半直接用 Sync 路徑的 `ofm_no_dly`；P2P 模式另外取 t3/t4 算 `dly_ms`。兩者相加取絕對值再除以 2 成 `mean_dly`，送 `u_moving_avg` 平滑後回到 offset 計算。',
    ('ptp_dly', "default"): '負責送出量測路徑延遲用的 PTP 訊息，並收集時間戳。觸發：gPTP / 1588 P2P 模式下每個 PPS 送一次 Pdelay_Req（`pdly_req_tx`），E2E 模式則由 `ptp_sync` 的 `i_dly_req`（收到 Sync 之後）觸發 Delay_Req。收到對方的 Pdelay_Req 時記下它的收到時間、序號與來源 port（`pdly_req_rx`），準備回 Pdelay_Resp。狀態機 WAIT_FOR_PDLY_REQ_EN 依情況設定要送的訊息（型別、長度 44 / 54 byte、目的 MAC：P2P 用不轉發的多播位址）→ TX_PDLY_REQ 送出 → WAIT_FOR_TX_PDLY_REQ_STAMP 等 MAC 回報送出時間戳：送 Pdelay_Resp 之後，用這個時間戳再送一個 Pdelay_Resp_Follow_Up（two-step）；送 Pdelay_Req / Delay_Req 時則記下 t1。訊息欄位跨到 host 時脈（`u_ptp_egress_data_cdc`）後組成 `ptp_tx_data`（L2 header + PTP 共用 header + 時間戳 + requestingPortIdentity，clockIdentity 由 MAC 插入 `FFFE` 產生），以 `o_ptp_tx_vld` 通知送出。回應訊息到達時以 `is_src_resp_match`（序號、port、clock ID 都相符）過濾，再輸出 t1–t4 與 correctionField（`o_dly_*`）給 `ptp_calc`。',
    ('ptp_egress', "default"): 'PTP 送出路徑的輸出接線：把內部 `ptp_tx_axis_*` 直接接到 `o_axis_*`（`tuser` 固定 0），下游的 `tready` 回接給內部，`o_ptp_egress_busy` 取自封包產生器的 busy。實際組封包的邏輯在 `vec_to_axis` 子模組裡。',
    ('ptp_ingress', "default"): 'PTP 收進路徑：`axis_to_ptp` 把收到的 PTP 封包收成一個寬向量 `ptp_ingress_data`，這裡把它按 byte 拆成陣列 `o_ptp_ingress_data` 給後續解析。`ptp_done` 固定為 1，表示使用端隨時可接收，向量不會卡住。每收到一個 PTP 訊息（`ptp_ingress_vld`）時把該封包的 `tuser`（時間戳相關旗標）鎖存，輸出成 `o_inp_axis_tuser`。',
    ('ptp_sync', "default"): '處理收到的 Sync / Follow_Up 訊息。IDLE 收到 Sync 時記下序號、來源 port / clock ID、本地收到時間 t2（`{i_sec, i_nano_sec}`）與 correctionField。若是 one-step（`flag[9]` two_step 為 0），Sync 本身就帶 t1，立即輸出 `sync_ld` 並發 `dly_req`（觸發送 Delay_Req）。two-step 時進 SYNC 狀態等 Follow_Up：序號、來源 port、clock ID 都與剛才的 Sync 相符才採用它帶的 t1 與 correctionField，然後輸出 `sync_ld` / `dly_req`；等待中又來新的 Sync 就以新的取代。',
    ('ptp_timer', "default"): 'PTP 本地時鐘：`{sec, nano_sec}`，奈秒帶 `W_FRAC_NS` 位小數。每拍加上增量 `inc`（標稱值加 DPLL 的頻率調整 `i_fa_adj`），所以頻率可以微調。為了時序，提前一拍算好「加兩次增量」的 `nano_sec_2inc_r`，並比較是否超過 10^9（`nano_sec_gt_bil`）：超過時秒數加一、奈秒減 10^9（小數保留），同時輸出一拍 `o_pps`。`i_sync_ts_vld` 時直接把時間設成 `i_sync_ts`（粗同步：秒與奈秒，小數清 0）。`o_dly_asymm_ns` 是累積的非對稱延遲修正取整數奈秒部分。',
    ('ptp_top', "default"): 'PTP 鎖定流程的控制旗標。`pps_det` 是一個 3 位移位暫存器：每個 PPS 移入 1，收到 Sync（`sync_ld`）就清 0——連續 3 個 PPS 都沒收到 Sync（`pps_det[2]`）視為失鎖。`latch_sync` / `latch_dly` 在 DPLL 致能的上升沿或失鎖時拉起，表示「下一個 Sync / Delay 結果要拿來重新粗同步」；用掉後清 0。`first_sync_rx` / `first_dly_rx` 記錄是否收到過 Sync / Delay 結果，`*_dpll_en` 版本表示 DPLL 致能後是否已完成第一次，失鎖或關閉 DPLL 時清除。`first_sync_rx_dpll_en` 輸出成 `o_ptp_en_sync_rx`，這四個旗標也放在狀態暫存器 `ptp_sync_stat` 供軟體查詢。',
    ('pulse_sync', "default"): '單拍脈衝跨時脈（toggle 式）：來源端每收到一個 `i_src_pulse` 就把 `src_pulse_reg` 翻轉一次；這個電位經同步器到目的端成 `dst_pulse_sync`，目的端再與前一拍比較（XOR），每次翻轉就產生一拍 `o_dst_pulse`。兩端都要等 `u_cdc_reset_handshake` 回報 init_done 才開始動作，避免 reset 放開時的雜訊被當成脈衝。兩個脈衝間隔太近（小於同步延遲）會合併或遺失。',
    ('reg_cdc', "default"): '多 bit 暫存器值的握手式跨時脈。A 端：`i_a_val` 時把值鎖進 `a_reg_q`；`a_val_qq` 在偵測到新請求（`a_val_q` 上升）時拉起並保持，直到 B 端回來的 ack（`b2a_ack` 經兩級同步）才放開，同時把值固定在 `a_reg_qq`。B 端把 `a_val_qq` 同步三級，看到它時取 `a_reg_qq`（此時已穩定）輸出到 `o_b_reg`，並以 `o_b_val` 通知。值在握手期間不變，所以多 bit 不會被拆開取樣；代價是兩次更新之間至少要隔一次完整往返。',
    ('reset_sync', "default"): '非同步 assert、同步 deassert 的 reset 同步器：`i_arst_n` 一拉低，所有級立刻進 reset；放開後 `i_srst | ~i_locked`（軟體 reset 或 PLL 尚未鎖定）經 `aasr_rst` → `aasr_rst_q` 兩級，對齊 `i_clk` 才放開 `o_arst_n`。PLL 失鎖時也會重新進 reset。',
    ('roce_ack', "default"): 'RoCE RC（可靠連線）接收端的 ACK / NAK 產生。每個封包的 header（Ethernet / IP / UDP / BTH）在 `i_hdr_valid` 時鎖存；`pending_*` 記住這個封包的資訊（是不是 STX 資料、是否為訊息的第一 / 最後封包、屬於哪個 sensor 通道），等封包收完（`i_pkt_done`，並帶有是否出錯）再決定回應。決策（依優先順序）：(1) 該通道尚未初始化——採用這個封包的 PSN 作為起點並 ACK；(2) 錯誤注入（測試用）——回 NAK 或 RNR NAK；(3) 啟用 RNR 且下游 STX 通道未就緒——回 RNR NAK（請對方稍後重送）；(4) PSN 等於期望值——接受，期望 PSN 加一、訊息結束時 MSN 加一，若封包要求 ACK（`ack_req`）就回 ACK；(5) PSN 大於期望值（中間掉包）——丟棄並回 NAK（sequence error，同一段只回一次，`has_nacked`）；(6) PSN 小於期望值（重複）——丟棄、不回應。新的 PSN / MSN 寫回每通道的狀態 RAM（`sts_ram_*`），回應封包由 `roce_ack_to_axis` 產生，丟棄判定（`pkt_err`）寫進 `err_fifo` 給資料路徑丟包。',
    ('roce_icrc', "default"): 'RoCEv2 ICRC 計算。進來的封包先經 `axis_mask_data` 把 IP / UDP / BTH 中規定不參與 ICRC 的欄位（TTL、checksum、FECN 等）以 `mask`（由六段 `hdr_mask` 組成）蓋成 1，再進 CRC：每個成交的 beat 由 `eth_crc_inst` 算出「累積到第 j 個 byte」的 `crc_next[j]`，`crc_s` 存整拍之後的值；最後一拍依 `tkeep` 找到最後一個有效 byte，取該位置的 CRC 取反成 `fcs_w`。`tkeep_reduced` 把幾種已知的 RoCE 尾拍長度（WRITE、WRITE IMM、AETH）對應成固定樣式。算好的 ICRC 寫進 `crc_buffer`，資料路徑到封包尾端時（`crc_pkt_done`）彈出，附加到封包後面。',
    ('routing_table', "default"): 'bridge 模式的 MAC 學習與查詢表。學習：每個 sensor 輸入收到封包 header（`hdr_valid` 上升）時取出來源 MAC（`hdr_data[95:48]`）放進 `mac_data`，`mac_valid` 等待 `u_rrarb_sensor` 授權；CAM 空閒時（沒有查詢請求）把「來源 MAC → 這個輸入的 one-hot」寫進 `routing_cam`。查詢：host 端送來 `i_mac_req` 時（查詢優先於學習），用 `u_rrarb_host` 選一個 host 埠，以它的目的 MAC 查 CAM；兩拍後得到結果 `o_dest_port`：廣播 MAC 或 PTP 多播位址送所有埠、全 0 MAC 丟棄、其餘用 CAM 查到的埠。另外偵測 PTP：目的位址是可轉發的 PTP 多播時拉 `o_chk_del_req`，Ethernet type 是 PTP 且訊息型別是 Delay_Req 時拉 `o_is_del_req`，給 bridge 計算駐留時間。',
    ('rrarb', "default"): '分組式輪詢（round-robin）仲裁器。`ptr` 指向上次得到授權者的下一個；請求分成 `N_GROUP` 組、每組 `GROUP_SIZE` 個，以降低大量請求時的邏輯深度。勝出順序：指標所在組裡、指標之後的請求（`ptr_hi`）→ 指標之後的組（`after_group`）→ 指標之前的組（`before_group`）→ 指標所在組裡、指標之前的請求（`ptr_lo`）——效果等同把所有請求攤平後從指標開始找第一個。鎖定規則與 priority_arb 相同：上一拍的授權仍在請求、或 `STICKY_EN` 且不 idle 時沿用 `gnt_d1` / `gnt_idx_d1`；不 idle 又沒鎖時輸出 0。只在 `idle` 時更新指標到這次授權者的下一個，所以每個請求者輪流得到一個完整封包。',
    ('rx_ls_parser', "default"): '低速（控制面）回覆封包共用一條輸出路徑，這裡做三件事。(1) 每個產生回覆的子模組（ECB、BOOTP、事件中斷）各自提供目的 host IP 與 payload 長度，依目前送出的來源 `out_axis_idx` 選一組（`hif_ip_addr`、`hdr_pld_len`）給 `u_axis_hdr` 組 IP / UDP header；ARP / ping 回覆自己帶完整 header，所以這兩項填 0。(2) 組好的封包經 `u_axis_buffer` 緩衝後，依封包附帶的 host 索引 `wout_axis_thost_idx` 只把 `tvalid` 送到那一個 host 埠的 `o_axis_tvalid[i]`，並把該埠的 `tready` 接回——資料匯流排對所有埠共用，以 valid 選埠。',
    ('rx_parser', "default"): '只接狀態暫存器：`stat_reg` 的 `inst_dec_stat` 固定為 0，`ipv4_chksum_err_cnt` 接到 IPv4 checksum 錯誤計數器 `parser_ipv4_chksum_err_cnt` 的低 32 bit，軟體可經 `u_reg_map` 讀到。rx_parser 主要的解析與分流邏輯在另外兩個六角形（欄位抽取・分類・IPv4 checksum，以及讀出控制・分流）。',
    ('s_apb_ram', "default"): 'APB 可存取的 RAM，同時給使用端讀寫。APB 端（`i_aclk`）把 `psel & penable` 轉成一拍的 `reg_wren` / `reg_rden`，並鎖存位址與寫入值；這兩個脈衝經 `u_wr_en_sync` / `u_rd_en_sync` 同步到使用端時脈（`i_pclk`）。使用端時脈下 RAM 只有一個埠，所以 APB 存取優先：同步後的 APB 讀寫那一拍，RAM 位址、資料、致能都改用 APB 的值；這時 `o_rd_data_valid` 為 0，使用端的讀取被擋下，之後再用 `addr_prev` 重讀一次。APB 讀值暫存在 `reg_rdata_q`，經 `u_rdy_sync` 回到 APB 時脈當 `pready`；位址超過 `R_CTRL` 時讀值是 `0xBADADD12`。',
    ('s_apb_reg', "default"): 'APB 控制暫存器本體：在 APB 時脈（`i_aclk`）下，寫入且位址合法（`!reg_addrerr`）時把 `reg_wdata` 寫進 `reg_ctrl[reg_addr]`，同時 `reg_wdval` 拉一拍；reset 值來自參數 `RST_VAL` 的每 32 bit。`reg_ready` 在任何讀寫後一拍回應 APB。控制值再送到 `u_ctrl_cdc` 搬到使用端時脈（`i_pclk`）；同時脈設定下則直接用 `reg_ctrl_q` 打一拍輸出成 `o_ctrl`。',
    ('sc_fifo', "default"): '單時脈 FIFO：`wr_en = wr & ~full` 時寫 `mem[wr_ptr]`、指標前進；`rd_en = rd & ~empty` 時讀出 `dout`，下一拍 `dval`。`count` 是目前筆數；`full` / `empty` / `afull` / `aempty` 都是暫存器輸出，由「下一拍的筆數」加上這拍是否還在讀寫算出，不會有組合路徑。依參數選擇記憶體樣式（LUT / block RAM / 一般）與同步或非同步 reset。`over` / `under` 標出滿時寫、空時讀的錯誤請求。',
    ('spi', "default"): 'SPI 位元組層控制器，支援 single / dual / quad（`spi_width` 0 / 1 / 2）與四種 SPI mode（CPOL / CPHA）。IDLE 收到 `start` 時鎖存這個 byte 的命令（讀 / 寫 / 是否結束、寬度、分頻 `prescaler`），拉低選定目標的 `CS_N`，SCK 停在 CPOL 電位，並先把第一筆資料放上 SDIO。CS_SETUP 固定等兩個 SCK 週期才開始時脈。之後 SEND / WAIT 兩個狀態交替翻轉 SCK（每 `prescaler + 1` 拍一次）：SEND 邊緣上把寫入資料左移、讀取時從 SDIO 取樣進 `rRdData`（每次 1 / 2 / 4 bit）；WAIT 邊緣上送出下一段寫入資料。一個 byte（`rSentCnt` 到 8）結束時：若是結束命令就拉高 CS 回 IDLE；若要求 turnaround（例如讀取前的 dummy cycle），進 TURNAROUND 空轉 `turnaround_len` 個時脈並放開 SDIO；否則立即接著下一個 byte（`cmd_ack` 通知上層），CS 保持低。讀滿一個 byte 時拉 `rd_data_valid`。',
    ('spi_ctrl_fsm', "default"): 'SPI 交易層：把軟體寫在 data buffer 裡的一筆交易（命令長度、寫入長度、讀取長度、turnaround 長度）拆成一連串 byte 命令交給 `spi`。`fsm_start` 時若設定合法就開始（`busy`，同時放在狀態暫存器 bit 0），否則設 `cmd_err`。狀態依序 SPI_CMD（送命令 / 位址 byte）→ SPI_WRITE（寫入資料 byte）→ SPI_TURN（需要時插入 turnaround）→ SPI_READ（讀取 byte）→ SPI_DONE，每個 byte 完成（`cmd_ack` 上升）才前進，`transaction_cnt` 計數已送的 byte，最後一個 byte 拉 `stop` 讓 CS 拉高。讀到的 byte 依位址低 2 位寫進 32 bit 字的對應 byte（`db_wr_data`），交易進行中 data buffer 由本 FSM 使用，閒置時才給 APB 存取。',
    ('streaming_cdc', "default"): '固定速率的跨時脈串流：來源端在目的端就緒（`dst_ready` 經 `u_dst_ready_sync` 同步）且 FIFO 未接近滿時寫入。有 `PHASE_INCREMENT` 設定時用相位累加器控制寫入速率：每拍加上增量，進位時才產生一次 `src_valid`，讓寫入速率等於目的端時脈的比例，FIFO 不會累積。目的端只要 FIFO 不空就讀（`fifo_rd_en = !fifo_empty`）。',
    ('sys_init', "default"): '開機初始化的觸發與完成旗標：`i_init` 的上升沿產生 `init_en`（一旦拉起就保持），啟動 `u_reg_init`（m_apb_reg）依序寫入初始暫存器表；`u_reg_init` 回報 `init_done` 後，`o_done` 被設起並保持到 reset。',
    ('uart', "default"): 'UART 收發核心。鮑率：`baud_counter` 每 `baud_div + 1` 拍產生一個 `baud_tick`，每個位元佔 `OVERSAMPLE` 個 tick（過取樣）。發送（`tx_en`）：TX_IDLE 線路保持 1；有資料（`tx_valid`）時依 `data_width`（5–8 bit）截取資料、算好同位元（`parity_mode`：無 / 奇 / 偶）與停止位長度，依序送 TX_START（0）→ TX_DATA（LSB 先送）→ TX_PARITY（有啟用才送）→ TX_STOP（1，長度依 `stop_bits_mode`）。接收有自己的鮑率計數器：偵測到起始位的下降沿就把計數器對齊（預設 2，補償兩級同步延遲），之後在每個位元中間取樣（可選 glitch filter：在一個視窗內多數決），檢查同位元與停止位，結果輸出 `rx_data` / `rx_valid` 以及 `rx_parity_error`、`rx_frame_error`、`glitch_error`。`loopback_en` 時 TX 直接接回 RX 供自我測試，`rts_n` / `cts` 提供硬體流量控制。',
    ('uart_ctrl_fsm', "default"): 'UART 的暫存器介面與 FIFO 管理。資料寬度設定 `data_width_sel`（00 / 01 / 10 / 11）轉成實際位元數 8 / 7 / 6 / 5 給核心。資料暫存器（APB 位址 0x40 / 0x44 / 0x48）：寫 0x40 把一個 byte 推進 TX FIFO（讀它可知 TX FIFO 是否滿）；讀 0x44 從 RX FIFO 取出一個 byte（FIFO 空時不取）；讀 0x48 得到最後一次讀出的 RX byte（`last_rx_byte`，不會從 FIFO 取）；其他位址讀到 `0xDEADBEEF`。APB 回應延遲兩拍（`data_pready_reg`）。狀態旗標都是 sticky：TX FIFO 空 / 幾乎滿 / 幾乎空、RX 同位元錯、frame 錯、glitch 錯、TX / RX 溢位，一旦發生就保持，直到軟體寫對應的清除位元（FIFO reset 也會清除 FIFO 相關的旗標）。`rx_fifo_level` 自己追蹤 RX FIFO 筆數（寫加一、讀減一）。',
    ('vec_to_axis', "default"): '把一個固定長度的向量送成 AXI-Stream 封包。`trigger` 上升沿啟動：資料佔 `D_CYCLES` 拍，必要時再補 `P_CYCLES - D_CYCLES` 拍 padding。狀態機 AXI_SEND（送資料，下游 ready 才前進）→ AXI_PAD（補零）→ AXI_PAD_LAST / AXI_LAST（最後一拍拉 `tlast`，`tkeep` 用參數 `TKEEP_VAL`）→ AXI_IDLE。`is_busy` 從觸發那拍到最後一拍被接受為止都是 1，上層據此避免重複觸發。',
    ('vec_to_axis_dyn_len', "default"): "長度可變版本的 vec_to_axis：`trigger` 上升沿時鎖存 `data`、`tuser` 與 `byte_len`，算出要送幾拍（`r_d_cycles`，不足一拍算一拍）與最後一拍的 `tkeep`（`~('1 << byte_len 的餘數)`）。之後每拍送 `r_data` 的第 `cnt` 段，最後一拍拉 `tlast`；長度剛好是整拍倍數時最後一拍 `tkeep` 全 1。`tuser` 整包都帶著觸發時的值，`is_busy` 表示正在送。",
})


# Layout of the APB RAMs (s_apb_ram instances): (module, instance) -> (intro, [(offset, content, bits, note)]).
# Offsets are bytes from the RAM's base; a string offset is a range written out.
RAM_MAPS = {
    ("dp_pkt_top", "u_config_ram"): [
        ("兩種配置", "每個虛擬埠（VP）一段 16 word（`0x40` byte），VP `n` 的位址 = 基底 + `n × 0x40`，最多 32 個 VP（`R_CTRL = 512` word）；"
         "下表都是 VP 0。同一段 16 word 有**兩種配置**，由參數 `BUFFER_4K_REG` 決定"
         "（[dp_pkt_top.sv#L269–L297](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/dp_pkt/dp_pkt_top.sv#L269-L297)）：\n\n"
         "- **4K 模式**（`BUFFER_4K_REG = 1`，**`HOLOLINK_top` 用的就是這個**，[HOLOLINK_top.sv#L1561](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/top/HOLOLINK_top.sv#L1561)）："
         "host buffer 是一個等間距的環——第 `n` 個 buffer 的起點 = `PAGE_LSB/MSB` + `n × PAGE_INC`，`n` 從 `MAX_BUFF` 的起始指標數到結束指標再繞回；"
         "指標 12 bit，所以最多 4096（4K）個 buffer。\n"
         "- **非 4K 模式**（`BUFFER_4K_REG = 0`，RTL 的預設值；RTL 註解 L221–L236 寫的是這個配置）：最多 4 個 buffer，各自一個起點位址（word 2–5），"
         "用 `roce_buf_mask` 的 4 個 bit 選哪些啟用，依序輪流。\n\n"
         "位址單位：buffer 起點、間距與狀態 RAM 的 `vaddr` 都以 **page = 128 byte**（`NUM_PAD_BITS = 7`）為單位；"
         "送出的 RETH 位址 = `vaddr << 7`，再接上 `PAGE_MSB[31:1]` 當 VA[63:33]。host 軟體（`data_channel.hpp`）以 4K 模式的配置寫入。", None),
        ("4K 模式（HOLOLINK_top 使用）", "", [
            (0x00, "`DP_QP`", "[23:0]<br/>[24]<br/>[31:25]", "目的 QP（CoE 時 [5:0] 是 channel）<br/>1722B 模式（`sensor_is_1722b`）<br/>`threshold_idx`：line 長度的 log2（byte），決定何時標 line end"),
            (0x04, "`DP_RKEY`", "[31:0]", "RETH 的 R_Key"),
            (0x08, "`DP_PAGE_LSB`", "[31:7]", "buffer 0 起點的 byte 位址 [31:7]（= page 編號的低 25 bit）"),
            (0x0C, "`DP_PAGE_MSB`", "[0]<br/>[31:1]", "起點 page 編號的 bit 25<br/>RETH 位址的 VA[63:33]（固定高位）"),
            (0x10, "`DP_PAGE_INC`", "[25:0]", "相鄰 buffer 的間距（page）；1722B 時不用"),
            (0x14, "`DP_MAX_BUFF`", "[27:16]<br/>[11:0]", "起始 buffer 指標<br/>結束 buffer 指標（到了繞回起始）"),
            (0x18, "`DP_BUFFER_LENGTH`", "[31:0]", "一個 frame 的 byte 數（也用來判斷 frame 最後一包）"),
            (0x1C, "（未用）", "", ""),
            (0x20, "`DP_HOST_MAC_LOW`", "[31:0]", "host MAC [31:0]"),
            (0x24, "`DP_HOST_MAC_HIGH`", "[15:0]", "host MAC [47:32]"),
            (0x28, "`DP_HOST_IP`", "[31:0]", "host IPv4 位址"),
            (0x2C, "`DP_HOST_UDP_PORT`", "[15:0]<br/>[16]", "host UDP 埠<br/>`md_disable`：不送 metadata 封包（單包模式）"),
            (0x30, "（未用）", "", ""),
            (0x34, "`DP_VLAN`", "[16:0]", "直接當 `tuser` 送往 `eth_pkt`：[15:0] VLAN TCI、[16] 插入 VLAN tag"),
            (0x38, "（未用）", "", ""),
            (0x3C, "`PSN`", "[23:0]", "目前 PSN；header FSM 每送一包回寫（host 可讀，寫入會被覆蓋）"),
        ]),
        ("非 4K 模式（BUFFER_4K_REG = 0）", "", [
            (0x00, "`roce_dest_qp`", "[23:0]<br/>[24]<br/>[31:25]", "目的 QP<br/>1722B 模式<br/>`threshold_idx`（line 長度 log2）"),
            (0x04, "`roce_rkey`", "[31:0]", "RETH 的 R_Key"),
            (0x08, "`roce_buf_start[0]`", "[25:0]", "buffer 0 起點（page）"),
            (0x0C, "`roce_buf_start[1]`", "[25:0]", "buffer 1 起點（page）"),
            (0x10, "`roce_buf_start[2]`", "[25:0]", "buffer 2 起點（page）"),
            (0x14, "`roce_buf_start[3]`", "[25:0]", "buffer 3 起點（page）；FSM 依目前 `buf_ptr[1:0]` 只讀其中一個"),
            (0x18, "`roce_buf_len`", "[31:0]", "一個 frame 的 byte 數"),
            (0x1C, "`roce_buf_mask`", "[3:0]", "4 個 buffer 的致能；送完一個 frame 換到下一個致能的 buffer"),
            (0x20, "`host_mac_lo`", "[31:0]", "host MAC [31:0]"),
            (0x24, "`host_mac_hi`", "[15:0]", "host MAC [47:32]"),
            (0x28, "`host_ip_addr`", "[31:0]", "host IPv4 位址"),
            (0x2C, "`host_udp_port`", "[15:0]<br/>[16]", "host UDP 埠<br/>`md_disable`"),
            (0x30, "`roce_buf_fixed_msb`", "[31:1]", "RETH 位址的 VA[63:33]"),
            (0x34, "VLAN", "[15:4]<br/>[3]<br/>[2:0]", "VLAN ID<br/>插入 VLAN<br/>PCP（重排成 `tuser = {[3], [2:0], 0, [15:4]}`）"),
            (0x38, "（保留）", "", ""),
            (0x3C, "`PSN`", "[23:0]", "目前 PSN（FSM 回寫）"),
        ]),
        ("FSM 讀取順序", "header FSM 從 `cfg_ram_addr[3:0]` = 0 開始逐拍加一，經上面的對照轉成實際的 word。RAM 讀出晚一拍，所以第 k 步收到的是第 k−1 步位址的資料。"
         "一個 frame 的第一包讀完全部，中間封包只讀前 7 步（buffer 與長度相關的設定），MAC / IP / UDP / VLAN 改用 Eth RAM 的快取。", [
            ("步 0→1", "`DP_BUFFER_LENGTH`（0x18）", "4K／非 4K 相同", "→ `roce_buf_len`"),
            ("步 1→2", "4K：`DP_PAGE_INC`（0x10）<br/>非 4K：`roce_dest_qp`（0x00）", "", "→ `roce_buf_inc`<br/>→ `roce_dest_qp`・1722B・threshold"),
            ("步 2→3", "4K：`DP_PAGE_LSB`（0x08）<br/>非 4K：`fixed_msb`（0x30）", "", "→ `roce_buf_start[24:0]`<br/>→ `roce_buf_fixed_msb`"),
            ("步 3→4", "4K：`DP_PAGE_MSB`（0x0C）<br/>非 4K：`buf_start[buf_ptr]`（0x08–0x14）", "", "→ `roce_buf_start[25]`・`fixed_msb`<br/>→ `roce_buf_start`"),
            ("步 4→5", "4K：`DP_QP`（0x00）<br/>非 4K：`roce_rkey`（0x04）", "", "→ QP・1722B・threshold<br/>→ `rkey`"),
            ("步 5→6", "4K：`DP_RKEY`（0x04）<br/>非 4K：`roce_buf_mask`（0x1C）", "", "→ `rkey`<br/>→ `roce_buf_mask`"),
            ("步 6→7", "4K：`DP_MAX_BUFF`（0x14）<br/>非 4K：`host_mac_lo`（0x20）", "", "→ 起始 / 結束指標<br/>→ MAC [31:0]"),
            ("步 7–B", "其餘：IP、UDP、MAC、VLAN", "", "只在 frame 第一包讀"),
        ]),
    ],
    ("ctrl_bus_evt_fsm", "u_config_ram"): (
        "前 32 word 是每個事件的程式起點，其餘放程式本體（`R_CTRL = 1024` word）。"
        "程式格式與各指令的行為見 [`ctrl_bus_evt_int`](@/rx_ls_parser/ctrl_bus_evt_int.md) 的序列器說明。",
        [
            (0x000, "事件 0 的程式起點", "[31:0]", "程式第一個 word 的 byte 位址（FSM 用 `>> 2` 當 word index）"),
            (0x004, "事件 1 的程式起點", "[31:0]", "同上"),
            ("…", "…", "", ""),
            (0x07C, "事件 31 的程式起點", "[31:0]", "同上"),
            ("0x080–0xFFC", "程式本體", "", "自由配置，從起點開始依序排列"),
            ("程式：第 1 word", "cmd word", "[2k+1:2k]", "第 k 條指令的 opcode：`00` POLL、`01` WRITE、`10` READ、`11` NOP（實際行為同讀取比對）；16 條用完再讀下一個 cmd word"),
            ("程式：每條指令", "APB 位址", "[31:0]", "`0xFFFF_FFFF` 表示程式結束"),
            ("", "資料", "[31:0]", "WRITE 的寫入值；POLL 的比對值；READ 時這格被寫回讀到的值"),
            ("", "遮罩（只有 POLL）", "[31:0]", "POLL 重複讀，直到 `讀值 & 遮罩 == 比對值`"),
        ]),
    ("roce_ack", "u_host_qp_ram"): (
        "固定只有 2 word（`R_CTRL = 2`），以 SIF TX 編號的最低位讀取，所以 SIF TX 2、3 會讀到 0、1 的內容（見 TX-10）。"
        "只有 host 埠 0 的 RAM 回應 APB 讀取。",
        [
            (0x0, "SIF TX 0（以及 2）", "[23:0]<br/>[28:24]", "host 端 QP（ACK / NAK 的目的 QP）<br/>RNR NAK 的 RNR timer"),
            (0x4, "SIF TX 1（以及 3）", "[23:0]<br/>[28:24]", "同上"),
        ]),
}


# Field tables for logic blocks that are memories or have a fixed layout: (module, id) -> [(title, rows)];
# the first row of each table is its header. Shown on the logic page and as its figure.
LOGIC_TABLES = {
    ("dp_pkt_top", "sts"): [("狀態 RAM 每筆欄位（89 bit）", [
        ["*位元", "名稱", "讀出時的意義", "STORE 寫回的值"],
        ["[0]", "已執行過", "0 = 這個 VP 第一次執行（is_first_run）", "1"],
        ["[1]", "is_last", "下一包是 frame 的最後一包", "nxt_pkt_is_last"],
        ["[2]", "pkt_is_done", "上一個 frame 已送完", "(is_last && 非 imm) || 單包模式"],
        ["[3]", "!is_new", "0 = 下一包是新 frame 的開始", "!pkt_is_imm（送完 metadata 後歸 0）"],
        ["[15:4]", "buf_ptr", "目前使用的 host buffer 編號", "imm 封包時換成 buf_ptr_nxt"],
        ["[16]", "line_end", "下一包結束在一個 line 的邊界", "nxt_pkt_le"],
        ["[40:17]", "psn", "下一包的 PSN", "psn + 1（1722B 的 imm 封包歸 0）"],
        ["[72:41]", "vaddr", "下一包的寫入位置（page = 128 B）", "roce_nxt_vaddr（本包位置 + 長度，進位到 page）"],
        ["[88:73]", "frame_num", "frame 編號", "imm 封包時加一"],
    ])],
    ("dp_pkt_top", "crcram"): [("CRC RAM 每筆欄位與存取時機", [
        ["*項目", "內容"],
        ["欄位", "[31:0] 這個 VP 目前 frame 的 CRC 中間值"],
        ["讀", "header FSM 不在 IDLE 時，位址 = crc_idx（啟動中的 VP）"],
        ["使用", "新 frame：起始值全 1；否則用讀出值接續計算"],
        ["寫", "dp_pkt 送完一包（crc_valid）時寫回 crc_out"],
        ["frame 結束", "讀出值 XOR dp_pkt_crc_xor → frame_crc，放進 metadata"],
    ])],
    ("dp_pkt_top", "ethram"): [("Eth RAM 每筆欄位", [
        ["*位元", "名稱", "來源（frame 第一包）"],
        ["[47:0]", "目的 MAC", "設定 RAM DP_HOST_MAC_LOW / HIGH"],
        ["[79:48]", "目的 IP", "設定 RAM DP_HOST_IP"],
        ["[95:80]", "目的 UDP 埠", "設定 RAM DP_HOST_UDP_PORT[15:0]"],
        ["[111:96]", "IPv4 header checksum", "7 級加法樹算出（單包模式的 imm 封包保留舊值）"],
        ["[112+W_USER-1:112]", "tuser（VLAN）", "設定 RAM DP_VLAN"],
    ]), ("存取時機", [
        ["*動作", "時機"],
        ["寫", "CALC 狀態且 fsm_cnt = 17（只有讀完整段設定的 frame 第一包會到這裡）"],
        ["讀", "FSM 不在 IDLE 時持續讀，位址 = 這次選中的 VP"],
    ])],
}


# More on each detail page, shown under its figure: (module, slug) -> markdown.
_U = "https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/"
DETAIL_MORE = {
    ("dp_pkt_top", "fsm"): f"""## 各狀態做什麼

`roce_state`（[dp_pkt_top.sv#L776–L915]({_U}dp_pkt/dp_pkt_top.sv#L776-L915)）。`fsm_cnt` 是讀設定 RAM 的步數，也是 CALC 內的時間軸。

| 狀態 | 做什麼 | 往下一個狀態 |
|---|---|---|
| IDLE | `axis_sif_arb`（rrarb）有選出的 VP（`sif_req`）時，記下 VP 編號 `sif_gnt_idx` 與 host 埠 `hif_gnt_idx`，送出狀態 RAM 讀取。同時累積各 VP 提早結束的 frame（`sif_eof`）。 | 有請求 → LOAD_STS |
| LOAD_STS | 等設定 RAM 第一筆讀出。決定這次送什麼：這個 VP 已有 frame 結束待處理（`sif_eof`）就送 **metadata**（`pkt_is_imm`，RDMA WRITE with Immediate），否則送資料；`pkt_len` = 暫存器 `dp_pkt_len`（page）換算成拍數。上一包的 CRC 已算好且 host 埠不忙時寫回 CRC RAM。 | 讀到資料 → GRANT |
| GRANT | `hdr_type = {{imm, 1722B}}`；決定這次要讀多少步（`fsm_cnt_max`：新 frame、最後一包或 metadata 讀 18 步，否則 7 步）與 commit 點（`fsm_cnt_target`，見下）；`dma_len` = metadata 128 byte，否則封包長度。 | → CALC |
| CALC | 每讀到一筆設定 `fsm_cnt` 加一，並跑位址計算管線（buffer 起點 + `PAGE_INC × buf_ptr`、`vaddr`、下一包位址、line end）。`fsm_cnt` = 15 把新的 PSN 寫回設定 RAM 的 `0x3C`；= 17 寫 Eth RAM。到 commit 點且條件成立時 **commit**：啟動 `dp_pkt` 搬 payload（`pkt_len_en`）與 `dp_pkt_hdr` 產生 header（`hdr_trigger`）。 | `fsm_cnt` 到 max 且已 commit → STORE |
| STORE | `fsm_cnt` ≥ 9 時把下一個狀態寫回狀態 RAM，更新 `sif_eof`（送完 metadata 清掉；資料包是 frame 最後一包時設起，下一輪就送 metadata）。 | → HDR_WAIT |
| HDR_WAIT | 等唯一的 header 產生器（`hdr_formation`）空下來。 | 不忙 → IDLE |

## commit 點（`fsm_cnt_target`）

| 情況 | commit 點 | 意義 |
|---|---|---|
| 這個 VP 第一次執行 | 18 | 所有設定讀完才送 |
| 單包模式（`md_disable`）且連續同一個 VP | 2 | 幾乎立刻送，背對背 |
| 新 frame、最後一包、metadata | 18 | header 要用到完整設定（MAC / IP / checksum） |
| 其他（frame 中間的資料包） | `DUMP_CLK_CYCLES`（4K 模式 7、非 4K 5） | 只需要位址相關的設定，其餘用 Eth RAM 快取 |

到 commit 點時若 host 埠還在送上一包（`pkt_len_en_stall`），或 VP 的資料還沒到（`commit_wait`），`fsm_cnt` 停住等（`fsm_cnt_hold`）；條件成立的那拍才真正 commit：
`pkt_commit = commit_pending && host 埠不忙 && 沒有 preempt && (metadata || VP 有資料)`（[L960–L961]({_U}dp_pkt/dp_pkt_top.sv#L960-L961)）。
因為 commit 可以等到上一包快送完才發生，header 的計算和上一包的傳送是重疊的。

## preempt（紅色路徑）

在 LOAD_STS / GRANT / CALC 處理**資料包**時，若同一個 host 埠上另一個 VP 的 frame 已經結束（`sif_eof` / `sif_wtlast`），或到 commit 點發現這個 VP 已沒有資料（`pkt_no_data_abort`），且 `hif_preempt` 允許，就放棄這次計算直接回 IDLE（[L952–L958]({_U}dp_pkt/dp_pkt_top.sv#L952-L958)）。
目的是讓 frame 結尾的 metadata 儘早送出，不被其他 VP 的資料包擋住。被放棄的 VP 狀態沒有寫回，下次重新計算，所以不會漏包或重送。
""",
    ("dp_pkt_top", "header"): f"""## RoCE header（70 byte，`hdr_roce`）

[dp_pkt_top.sv#L1155–L1170]({_U}dp_pkt/dp_pkt_top.sv#L1155-L1170)。依 byte 順序：

| 層 | 欄位 | 值 |
|---|---|---|
| Ethernet（14） | 目的 MAC / 來源 MAC / EtherType | host MAC（Eth RAM）／裝置 MAC／`0x0800` |
| IPv4（20） | version・IHL・DSCP・ECN | 4・5・0・0 |
| | total length | `dma_len + 60`（WRITE with IMM 時 `+ 64`） |
| | ID・flags・offset・TTL・protocol | 0・DF（`2`）・0・64・UDP（17） |
| | header checksum | Eth RAM 的快取值（見下） |
| | 來源 / 目的 IP | 裝置 IP／host IP |
| UDP（8） | 來源埠 / 目的埠 | 暫存器 `dp_pkt_dev_udp_port`／設定 RAM 的 host UDP 埠 |
| | length・checksum | `dma_len + 40`（IMM `+ 44`）・0（不使用） |
| BTH（12） | opcode | `0x2A` RDMA WRITE Only；metadata 或單包模式的最後一包用 `0x2B` WRITE Only with Immediate |
| | flags・P_Key・dest QP・PSN | 0・`0xFFFF`・設定 RAM 的 QP・狀態 RAM 的 PSN |
| RETH（16） | VA | `vaddr << 7`（page → byte），VA[63:33] 取設定 RAM 的 `PAGE_MSB[31:1]` |
| | R_Key・DMA length | 設定 RAM 的 R_Key・`dma_len`（metadata 固定 128） |

**ImmDt（4 byte）**：4K 模式 `{{PSN[19:0], buf_ptr[11:0]}}`，非 4K 模式 `{{PSN[23:0], 6'h0, buf_ptr[1:0]}}`（[L1309]({_U}dp_pkt/dp_pkt_top.sv#L1309)）——host 由此知道哪個 buffer 已經填滿。

**metadata 內容**（`wr_imm_data`，[L1310]({_U}dp_pkt/dp_pkt_top.sv#L1310)）：旗標（bit 0 `unsync`：frame 與封包邊界沒對齊、補了 padding；bit 1 `bpw_only`）、PSN、`frame_crc`（整個 frame 的 CRC XOR `dp_pkt_crc_xor`）、frame 開始的 PTP 時間（`sof_ptp`）、這個 frame 的 buffer 位址、`frame_num`、目前 PTP 時間。

**IPv4 checksum 只算一次**：checksum 用 5 級加法樹算（[L1172–L1188]({_U}dp_pkt/dp_pkt_top.sv#L1172-L1188)），把來源 / 目的 IP 和 payload 長度與固定欄位的和（常數 `0xC52D`）加總。它只在讀完整段設定的封包（frame 第一包、最後一包、metadata）時算，存進 Eth RAM；frame 中間的資料包直接沿用。這成立的前提是資料包長度固定——`dp_pkt` 每包一律送 `dp_pkt_len` 拍，資料不足時補 0。

## CoE header（46 byte，`hdr_coe`，1722B 模式）

[L1256–L1269]({_U}dp_pkt/dp_pkt_top.sv#L1256-L1269)。不經 IP / UDP，直接是 Ethernet 封包：

| 欄位 | 值 |
|---|---|
| 目的 / 來源 MAC | host MAC／裝置 MAC |
| EtherType・subtype・sv | `0x22F0`・`0x82`・1 |
| stream ID | 固定 `0x0000_0000_AAAA_AAAA` |
| ACF 訊息型別・感測器 ID | `0x0C`・VP 編號 |
| 時間戳 | 目前 PTP 時間 64 bit |
| sequence number・channel | PSN[7:0]・設定 RAM QP[5:0] |
| flags[3:0] | 1 = frame 開始（新 frame）、2 = frame 結束（metadata / 單包最後一包） |
| flags[7:4] | 1 = 這包結束在 line 邊界 |
| frame 編號・byte offset | `frame_num[1:0]`・位址[27:0] |

RTL 中 VLAN 與 line type 欄位被註解掉，VLAN 改由 `eth_pkt` 依 `tuser` 插入。
""",
    ("packetizer", "prog"): f"""## 控制暫存器 `pack_ctrl`（0x0100_000C）

[packetizer_top.sv#L128–L138]({_U}packetizer/packetizer_top.sv#L128-L138)：

| 位元 | 欄位 | 意義 |
|---|---|---|
| [15:0] | `ld_arr` | 每一列是否讀入新的輸入拍（bit k = 第 k 列） |
| [16] | `pad_enable` | frame 結尾補齊 |
| [17] | `duplicate` | 每一拍同時寫到所有 VP |
| [23:20] | `max_addr` | 排程的最後一列（0–15），到了繞回 0 |
| [27:24] | `latency` | 開始輸出前先累積幾拍歷史（實際只能到 8，見 PK 系列注意事項） |
| [28] | 致能 | 0 = bypass（資料原樣通過） |

## 設定 RAM 的寫法

`pack_ram_addr`（0x04）[15:4] 選 RAM、[3:0] 選列；寫 `pack_ram_data`（0x08）一次寫入一個 RAM 的一列 32 bit。三組 RAM 依序排成 CLEAR、SORT、VP，每個 32 bit × 16 列。
順序：先寫 `pack_ctrl`，再逐列寫 RAM——每次寫 RAM 都會重新載入 `ld_arr` 的移位暫存器，所以串流進行中改 RAM 會打亂排程。

## 每一列發生什麼

1. 排程 FSM 在列 `r`：若 `ld_arr[r]` = 1，讀進一拍新的輸入，歷史管線往前推一格；否則這一列不讀（輸入端 stall）。
2. SORT RAM 第 `r` 列：每個歷史拍內的位元怎麼重新排列（例如 RAW10 解包）。
3. CLEAR RAM 第 `r` 列（延遲 `PACK_PIPE_COUNT` 拍對齊）：每個輸出單位要從哪一個歷史拍取。
4. VP RAM 第 `r` 列：這一拍的結果屬於哪個 VP（`select`），是否 commit 寫入。
5. 列號加一，到 `max_addr` 繞回 0。一個 line 結束時，若 `latency` ≠ 0 進 WAIT2，不讀輸入、把歷史排空。
""",
    ("eth_pkt", "vlan"): f"""## 插入的位置與內容

Ethernet 封包的 byte 0–5 是目的 MAC、6–11 是來源 MAC；VLAN tag 插在 byte 12，內容是 `81 00`（TPID）加上 2 byte TCI（PCP[15:13]・DEI[12]・VLAN ID[11:0]）。原本 byte 12 起的 EtherType 與後面所有資料往後移 4 byte。

要不要插、TCI 是什麼，由每個來源送進 `eth_pkt` 的 `tuser` 決定（`{{插入, TCI}}`）。Data Plane（`dp_pkt_top`）的 `tuser` 取自設定 RAM 的 `DP_VLAN`：4K 模式下 [15:0] TCI、[16] 插入。

## 逐拍行為（`axis_insert`，`BIT_OFFSET` = 96）

- 封包第一拍：鎖住 `tuser[16]`（這個封包要不要插）。不插就整包原樣通過。
- 64 bit 介面：byte 12 落在第 2 拍（byte 8–15），這一拍輸出 `原 byte 8–11 + 81 00 TCI`，之後每拍都是「上一拍高 4 byte + 本拍低 4 byte」。
- 512 bit 介面：插入點在第一拍內，第一拍就是「原 0–11 + tag + 原 12–59」，之後每拍接上一拍溢出的 4 byte。
- 最後一拍：原資料的有效 byte 數加 4 若超過一拍寬度，多送一拍（`tkeep` 只有溢出的那幾個 byte）。
""",
    ("axis_reg", "skid"): """## 逐拍：下游突然不 ready 時

| 拍 | 上游送 | 下游 ready | `r`（輸出） | `sr`（skid） | 對上游的 ready |
|---|---|---|---|---|---|
| 0 | A | 1 | A | — | 1 |
| 1 | B | **0** | A（沒被取走，保持） | **B（接住）** | 1 → 下一拍變 0 |
| 2 | C（上游看到 ready = 0，保持 C） | 0 | A | B | 0 |
| 3 | C | 1 | **B**（從 skid 補） | — | 1 |
| 4 | D | 1 | C | — | 1 |

重點：第 1 拍下游剛掉 ready 時，上游已經在同一拍送出了 B——如果沒有 skid，B 就會遺失，除非把下游 ready 組合地直接接回上游。skid 讓 ready 晚一拍才降，代價是多一格暫存。

`SKID = 0`：只有 `r` 一格，`o_axis_rx_tready = !r_valid || 下游 ready`，ready 是組合路徑，時序較差但少一組暫存器。
""",
    ("rrarb", "grant"): """## 舉例（4 個請求者，round-robin）

| 拍 | req | 上一拍 gnt | idle | 這拍 gnt | 原因 | ptr 之後 |
|---|---|---|---|---|---|---|
| 0 | 0110 | 0000 | 1 | 0010（1） | 從 ptr = 0 開始找，第一個是 1 | 2 |
| 1 | 0110 | 0010 | 0 | 0010 | 持有者 1 還在請求 → 鎖住 | 2 |
| 2 | 0100 | 0010 | 0 | 0000 | 持有者放手，但不是 idle → 先不給 | 2 |
| 3 | 0101 | 0000 | 1 | 0100（2） | idle，從 ptr = 2 找 | 3 |
| 4 | 0001 | 0100 | 1 | 0001（0） | 2 放手且 idle，從 3 找，繞回 0 | 1 |

`idle` 通常接「目前沒有封包在傳」（`axis_arb` 的 `!pkt_active`），所以授權以封包為單位輪流。`STICKY_EN` 時 idle 為 0 就一直鎖住。請求數多時分組搜尋（每組 `GROUP_SIZE` 個）以縮短組合路徑，結果與攤平搜尋相同。
""",
    ("priority_arb", "grant"): """## 與 rrarb 的差別

鎖定規則相同（持有者還在請求就不換；不 idle 就不給新的）。差別只在挑新的那一刻：priority_arb 一律挑 **index 最小** 的請求，沒有指標。
結果是 index 小的來源永遠優先，大的可能被餓死——適合優先權本來就有高低的地方，例如 `dp_pkt_ts` 的時間戳寫入、`ctrl_bus_evt_fsm` 的事件服務順序（事件 0 最優先）。
""",
    ("axis_arb", "arb"): """## 資料路徑

1. 每一路輸入可選一級 `axis_reg`（`REG[i]`），切斷時序。
2. 仲裁器（`ARB_TYPE` 選 rrarb 或 priority_arb）的 `req` = 各路 `tvalid`，`idle` = `!pkt_active`：`pkt_active` 在授權的那一路送第一拍時設起，看到它的 `tlast` 清掉，所以封包中途不換人。
3. 授權的那一路經多工器接到輸出 `axis_reg`，同時把它的 index 放在 `o_axis_idx`，下游可據此知道封包來源（例如 `rx_ls_parser` 依此選 host IP）。
4. 只有被授權那一路的 `tready` 會拉起，其他路被反壓。
""",
    ("axis_buffer", "path"): """## 寬度轉換與 FIFO

輸入 → `u_axis_in_gearbox`（`IN_WIDTH` → `CENTER_WIDTH`，放寬）→ FIFO（同時脈或跨時脈，深度 `BUF_DEPTH`）→ `u_axis_out_gearbox`（`CENTER_WIDTH` → `OUT_WIDTH`，縮窄）→ 輸出。中間存 `{tlast, tuser, tkcnt, tdata}`，`tkeep` 壓成「最後有效 byte 的索引」以省寬度。

## WAIT2SEND

- 寫入端每寫完一包（含 `tlast` 的那拍）封包計數加一，以 Gray code 經 `u_pkt_cnt_sync` 跨到讀出端。
- 讀出端比較「已寫入封包數」與「已讀出封包數」，不同才表示 FIFO 裡有完整封包可讀（`packet_available`）。
- 所以輸出一定是整包連續送出，不會在封包中間因為 FIFO 空而斷流——下游（例如 MAC）若不能容忍封包內空拍，就要開 `WAIT2SEND`。
- 代價：每包的延遲至少是整包寫完的時間（store-and-forward）。

## 固定延遲（`LATENCY_CNT`）

讀出端在 FIFO 空或剛送完一包時進入等待，計數到 `LATENCY_CNT` 拍才讀；之後的封包用 `latency_buffer` 記下的偏移接續，使封包之間維持固定間隔。
""",
    ("virtual_port", "flow"): """## 寫入端（packetizer 時脈）

`HOLOLINK_top` 使用 `DYNAMIC_VP = 0`：packetizer 每拍輸出一個寬向量和 `ctrl = {select, commit}`；`commit && din_valid` 時取 `din[select × VP_SIZE +: VP_SIZE]` 這一段寫進跨時脈 FIFO。FIFO 不對寫入端背壓（`NO_BACKPRESSURE`），上游要看 `almost_full`（約 7/8）停止讀取。

## 讀出端（host 時脈）的閘控

`tvalid` 只有在下列任一條件成立時才放行：

| 條件 | 意義 |
|---|---|
| FIFO 不是 almost empty | 至少有約一包的資料，取一包不會中途斷流 |
| 下游已經在取（ready） | 封包進行中，繼續送 |
| FIFO 裡已有 frame 結尾（`tlast_buffered`） | frame 最後一包可能不滿一包，不必等 |

這是因為 `dp_pkt` 在一個封包期間**不看 `tvalid`**，每拍都把資料當成有效；VP 必須保證一旦開始就能連續供應整包。
""",
    ("axis_remove", "vlan"): """## 判斷與移除

- `rx_parser` 從 header 判斷 byte 12–13 是否為 `0x8100`（`is_vlan`，[rx_parser.sv#L246](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/rx_parser/rx_parser.sv#L246)）；`axis_remove` 的致能是 `buf_is_vlan && !buf_is_btx`——bridge 轉送的封包（btx）保留 VLAN 原樣轉出，其餘移除 byte 12–15。`o_removed_data` 在 `rx_parser` 沒有接，VLAN TCI 由 `rx_parser` 另外從 header 取出（`r_vlan_tci`）。
- 移除後 byte 16 起的資料往前移 4 byte：第一拍（64 bit 介面是第 2 拍）輸出「移除點之前 + 移除點之後」，之後每拍都是「本拍低位 + 上拍高位」。
- 原封包最後一拍的有效 byte 數若 ≤ 4，這些 byte 已併入前一拍，輸出少一拍；`tkeep` 跟著重算。
- 不是 VLAN 封包時整包原樣通過，`o_removed_data` 為 0。
""",
}


# How a module works, for modules whose own page had little or nothing (shown under 運作).
MODULE_MORE = {
    "axis_drop": "去掉每個封包**開頭**的 `DROP_WIDTH` bit，後面的資料往前補齊（與 `axis_drop_tail` 去尾端相對）。\n\n"
                 "- 狀態機：封包第一拍起進 `STATE_DROP`，被丟的拍不輸出；丟完後進 `STATE_SEND`，每拍輸出「本拍低 `VAL_BITS` + 上一拍剩下的高位」；"
                 "`DROP_WIDTH` 剛好是整拍時走 `STATE_SEND_EVEN` 直接搬。\n"
                 "- 最後一拍：原資料往前移之後若還有剩（`tkeep_final` 上半不為 0），多送一拍 `STATE_SEND_PAD`；`tkeep` 依移動的 byte 數重算。\n"
                 "- 只有封包長於 `DROP_WIDTH` 時才有輸出；只有一拍的封包整包丟掉。\n\n"
                 "| 使用處 | `DROP_WIDTH` | 用途 |\n|---|---|---|\n"
                 "| `ptp_ingress` | 14 × 8 | 去掉 Ethernet header（14 byte），留下 PTP 訊息本體給 `axis_to_ptp` 解析 |\n"
                 "| `roce_icrc` | 6 × 8 | 去掉目的 MAC（6 byte），剩下的來源 MAC + EtherType 正好 8 byte，接著被 `axis_mask` 蓋成全 1——ICRC 規定的 8 byte 填充欄位 |",
    "axis_gearbox": "AXI-Stream 寬度轉換。\n\n"
                    "| 情況 | 做法 |\n|---|---|\n"
                    "| 輸入 = 輸出寬度 | 直接接線 |\n"
                    "| 放寬且為整數倍（例如 64 → 512） | 依序把 `DOUT/DIN` 拍輸入填進一拍輸出（`cnt_r` 指位置），填滿或遇到 `tlast` 就送出；未填的 byte `tkeep` 為 0 |\n"
                    "| 縮窄且為整數倍（例如 512 → 64） | 一拍輸入拆成多拍輸出，依 `tkeep` 送到最後一個有效 byte 為止 |\n"
                    "| 非整數倍 | 用 `DIN + DOUT` 寬的暫存區累積 byte，夠一拍輸出就送；`tlast` 時把剩餘的一次清出（flush） |\n\n"
                    "`tuser`：整數倍時直接帶過；`USER_LAST_BEAT_MASK` 標出只在封包最後一拍有效的 `tuser` 位元。"
                    "用在 `axis_buffer` 與 `axis_buffer_tx` 的兩端（進 FIFO 前放寬、出 FIFO 後縮回）。",
    "dc_fifo_stub": "`dc_fifo_generic` 的包裝：把埠名改成 `wren` / `wrdin` / `rden` / `rddout` 等，並把非同步 reset `rst` 固定為 0（只用兩端各自的同步 reset）。"
                    "模擬時加上溢位 / 讀空的 assertion。被 `axis_buffer`、`axis_buffer_tx`、`streaming_cdc` 用作跨時脈 FIFO；"
                    "指標與旗標的運作見 [`dc_fifo_generic`](@/lib/dc_fifo_generic.md)。",
    "edge_to_pulse": "把輸入電位的邊緣轉成脈衝。每個 bit 打一拍後與本拍比較：`EDGE_TYPE` = `RISING` 偵測上升、`FALLING` 偵測下降、其他值兩者都偵測。"
                     "偵測到的那一拍立即輸出（組合路徑），`PULSE_WIDTH` > 1 時再由計數器延長到共 `PULSE_WIDTH` 拍。"
                     "用在 `uart_ctrl_fsm`，把 APB 寫入的控制位元變成單拍觸發。",
    "reg_fifo": "用暫存器串成的小 FIFO（預設深度 2），不用 RAM。資料從 `reg_fifo[0]`（= `din`）往 `reg_fifo[DEPTH]` 推進，"
                "每一級在「它後面還有空位」時才前進（`reg_en[i] = !(&reg_valid[DEPTH+1:i])`），讀取時最後一級空出來，整串往前移。"
                "輸出 `dout` 永遠是最後一級，`dval` 表示它有效——不必先發讀取，資料就已在輸出（first-word fall-through）。"
                "`full` / `empty` 是組合輸出；`over` / `under` 標出滿時寫、空時讀。用在 `dp_pkt_ts`（時間戳）與 `ctrl_bus_evt_fsm`（事件向量）。",
    "ptp_parser": "解析一個 PTP 訊息（`axis_to_ptp` 收成的 byte 陣列，已去掉 Ethernet header）。固定位置取出共用 header 欄位："
                  "byte 0 訊息型別（[3:0]）與 majorSdoId（[7:4]）、byte 1 版本、byte 4 domain、byte 6–7 flags、byte 8–13 correctionField 的奈秒部分、"
                  "byte 20–27 來源 clock ID、byte 28–29 來源 port、byte 30–31 序號，以及之後的時間戳與 requestingPortIdentity。\n\n"
                  "只有同時符合下列條件的訊息才算數：PTP 版本 2、profile 對（gPTP 時 majorSdoId = 1，否則 0）、domain 等於設定值、**封包沒有 VLAN**（`tuser[16]` = 0）。"
                  "接著依訊息型別拉對應的 `o_*_msg_vld`：Sync（0）、Follow_Up（8）、Delay_Resp（9）、Pdelay_Req（2）、Pdelay_Resp（3）、Pdelay_Resp_Follow_Up（A）。",
    "prbs_lfsr_hc": "PRBS31 產生器的一步（純組合邏輯）：多項式 x³¹ + x²⁸ + 1，輸入目前的 31 bit 狀態 `state_in`，一次前進 `DATA_WIDTH`（8 或 16）bit，"
                    "輸出下一個狀態 `state_out`；`data_in` 會一起 XOR 進去（測試資料產生時為 0）。`data_gen` 每送一拍用它前進，輸出取狀態的反相當測試資料。",
    "lfsr_hc": "32 bit CRC 的平行計算（純組合邏輯）：輸入目前的 32 bit 狀態 `state_in` 與一拍資料 `data_in`（寬度 `DATA_WIDTH`），"
               "輸出處理完這一拍之後的狀態 `state_out`，整拍展開成 XOR 樹，一拍算完。"
               "`dp_pkt` 的 `frame_crc_inst` 以整個資料寬度（`W_DATA`）用它，每個資料 beat 前進一次，累積整個 frame 的 CRC（起始值與跨封包接力見 dp_pkt_top 的 CRC RAM）。",
}


# What a reader should come away with from each detail page: (module, slug) -> [points]. Shown as 重點,
# right under 概要, before the figure.
DETAIL_POINTS = {
    ("dp_pkt_top", "fsm"): [
        "**一個 FSM 服務所有 VP 與 host 埠**：每次只處理一個封包的 header，VP 之間靠狀態 RAM 記住各自的進度，所以加 VP 不加邏輯。",
        "**計算和傳送重疊**：FSM 先讀設定、算位址，到 commit 點才啟動 payload 與 header；commit 可以等上一包快送完才發生，封包之間幾乎沒有空檔。",
        "**中間封包走快路徑**：只讀 7 個設定 word（commit 點 7），MAC / IP / checksum 用 Eth RAM 的快取；frame 第一包、最後一包、metadata 走完整的 18 步。",
        "**frame 結尾的 metadata 優先**：其他 VP 的 frame 結束時，正在算的資料包可以被 preempt 放棄，讓 metadata 先送；被放棄的狀態沒寫回，不會漏包。",
        "**每個 frame = 若干資料包 + 一個 metadata 包**：metadata 用 WRITE with Immediate，host 收到 ImmDt 就知道哪個 buffer 已經填滿。",
    ],
    ("dp_pkt_top", "header"): [
        "**兩種封裝**：一般是 RoCEv2 RDMA WRITE（Ethernet + IPv4 + UDP + BTH + RETH，70 byte）；1722B 模式是 CoE（直接 Ethernet，EtherType `0x22F0`，46 byte）。",
        "**資料直接寫進 host 記憶體**：RETH 的位址 = 狀態 RAM 的 `vaddr` × 128 byte，每包往後推；host 不必解析 payload。",
        "**IPv4 checksum 只算一次**：存在 Eth RAM 給整個 frame 用，成立的前提是每個資料包長度固定（`dp_pkt_len`，不足補 0）。",
        "**metadata 帶 frame 的完整性與時間**：frame CRC、frame 開始時間、buffer 位址、frame 編號，host 用來檢查與對時。",
    ],
    ("packetizer", "prog"): [
        "**排程是可程式的**：像素格式的轉換（例如 RAW10 解包）不寫死在 RTL，而是寫進三組 16 列的 RAM，由 FSM 一列一列執行。",
        "**每一列 = 讀不讀輸入 + 怎麼排列 + 寫到哪個 VP**：`ld_arr` 決定讀入、SORT / CLEAR RAM 決定位元組怎麼重排、VP RAM 決定輸出到哪個虛擬埠。",
        "**輸入速率會被排程降低**：`ld_arr` 某列為 0 時那一拍不讀輸入，上游會被 stall。",
        "**設定順序有講究**：先寫 `pack_ctrl` 再寫 RAM；串流進行中改 RAM 會打亂排程。",
    ],
    ("eth_pkt", "vlan"): [
        "**要不要 VLAN 由每個封包自己決定**：來源把 `{插入, TCI}` 放在 `tuser` 裡，不是全域設定。",
        "**插入 = 在 byte 12 塞 4 byte**：`81 00` + TCI，後面所有資料往後移 4 byte，最後可能多出一拍。",
        "**Data Plane 的 VLAN 來自設定 RAM 的 `DP_VLAN`**：每個 VP 可以有不同的 VLAN。",
    ],
    ("axis_reg", "skid"): [
        "**目的**：切斷 `tdata` / `tvalid` 與反方向 `tready` 的組合路徑，又不降低吞吐量。",
        "**為什麼要第二格**：`tready` 打一拍後，下游剛停的那一拍上游已經送出資料，需要 `sr` 接住，否則會丟。",
        "**`tready` = `!skid`**：只看 skid 格有沒有被佔用，與下游這拍的 ready 無關，所以是暫存器輸出。",
        "**下游恢復時沒有空拍**：先從 `sr` 補，再接上游。",
    ],
    ("rrarb", "grant"): [
        "**持有者優先**：上一拍拿到 grant 的人只要還在請求就繼續給它，所以一個封包不會被切斷。",
        "**只在 idle 時換人**：何時算 idle 由使用端接線決定，通常是「沒有封包在傳」。",
        "**輪流**：換人時從上次得主的下一個開始找，每個請求者輪流得到一個完整封包，不會餓死。",
    ],
    ("priority_arb", "grant"): [
        "**鎖定規則與 rrarb 相同**：持有者還在請求就不換，不 idle 就不給新的。",
        "**挑新的時永遠取 index 最小的**：適合本來就有優先順序的場合，但低優先的可能等很久。",
    ],
    ("axis_arb", "arb"): [
        "**以封包為單位仲裁**：`pkt_active` 從第一拍到 `tlast` 都為 1，期間不換輸入，輸出端封包不會交錯。",
        "**下游知道封包來自哪一路**：`o_axis_idx` 跟著資料送出。",
        "**仲裁方式可選**：`ARB_TYPE` 選 round-robin 或固定優先。",
    ],
    ("axis_buffer", "path"): [
        "**寬度只在兩端轉換**：進 FIFO 前放寬、出 FIFO 後縮回，FIFO 本身可同時脈或跨時脈。",
        "**WAIT2SEND = store-and-forward**：整包寫完才開始讀，保證輸出封包中間不斷流，代價是延遲至少一整包。",
        "**整包判斷靠封包計數**：寫入端每寫完一包計數加一，以 Gray code 跨時脈給讀出端比較。",
    ],
    ("virtual_port", "flow"): [
        "**一個 packetizer 輸出拆成多個 VP**：每拍依 `select` 取寬向量的一段寫進該 VP 的跨時脈 FIFO。",
        "**讀出端要保證整包連續**：`dp_pkt` 在封包期間不看 `tvalid`，所以 VP 只在 FIFO 夠一包（或已有 frame 結尾）時才放行。",
        "**寫入端沒有背壓**：上游必須看 almost full 自己停，否則會溢位。",
    ],
    ("axis_remove", "vlan"): [
        "**收到的 VLAN 封包先把 tag 拿掉**：後面的解析器都假設沒有 VLAN，欄位位置固定。",
        "**bridge 轉送的封包保留 VLAN**：致能條件是 `is_vlan && !btx`。",
        "**移除 = byte 12–15 拿掉，後面往前補 4 byte**：最後一拍可能少一拍。",
    ],
}
