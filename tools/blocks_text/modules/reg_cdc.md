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

### 時序

![reg_cdc 四相握手時序](@/timing/reg_cdc_handshake.svg)

單次寫入的逐拍時序（A 時脈 10 ns、B 時脈 17 ns，寫入 `0xA5`）。圖上的編號：

1. `i_a_val` 拉高一拍，`i_a_reg` 帶新值。
2. `a_val_q && !a_val_qq`：`a_reg_q` 複製到 `a_reg_qq`，請求 `a_val_qq` 拉高。
3. 請求經 `a2b_val_sync[0..1]` 同步後，B 端在 `[1] && ![2]` 那一拍把 `a_reg_qq` 鎖進 `o_b_reg`；`o_b_val`（`a2b_val_sync[2]`）與 `b2a_ack` 同拍拉高（兩者都由 `a2b_val_sync[1]` 打一拍）。
4. ack 經 `b2a_ack_sync` 兩級回到 A 端，`b2a_ack_sync[1]` 拉高後 `a_val_qq` 清除。
5. 請求放下同步到 B 端，`b2a_ack` 放下。
6. ack 放下同步回 A 端，握手結束。
