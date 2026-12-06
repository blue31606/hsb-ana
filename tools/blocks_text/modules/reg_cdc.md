[reg_cdc.sv#L16–L88](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/misc/reg_cdc.sv#L16-L88)：四相握手。

| 步驟 | 時脈域 | 動作 |
|---|---|---|
| 1 | A | `i_a_val` 時把資料存進 `a_reg_q`；下一拍若沒有握手在進行（`!a_val_qq`），把 `a_reg_q` 複製到 `a_reg_qq` 並拉高請求 `a_val_qq` |
| 2 | B | 請求經 3 級同步，上升緣時鎖住 `a_reg_qq`（此時它已穩定），`o_b_val` 拉高一段時間；回 `b2a_ack` |
| 3 | A | ack 經 2 級同步後放下請求 |
| 4 | B | 看到請求放下，放下 ack |

**`i_a_val` 在握手期間的行為**：

- 握手進行中（`a_val_qq = 1`）又來一次 `i_a_val`：`a_reg_q` 被更新，不另外發起握手；B 端維持舊值，直到下一次 `i_a_val`。
- 請求已放下、ack 尚未同步回來（`b2a_ack_sync[1] = 1`）時來一次 `i_a_val`：`a_reg_qq` 被更新，請求在 ack 放下前不會拉高。

在 `s_apb_reg` 中，每個控制暫存器各有一個 `reg_cdc`，`i_a_val` 都接同一個 `reg_wdval`（[s_apb_reg.sv#L94](https://github.com/nvidia-holoscan/holoscan-sensor-bridge/blob/41cecaa81ab906a55e7ec22e5e6989f7e602a4c8/fpga/nv_hsb_ip/lib_apb/s_apb_reg.sv#L94)），區塊內任何一個暫存器被寫入時，所有暫存器同時發起握手。
