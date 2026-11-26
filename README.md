# gothi-fmtx

Modules for [gothi](https://github.com/n900-resurrection/n900-gothi) that control the **FM transmitter** of the N900 (`fmtx-middleware`, the command `fmtx_client`): the phone plays its music on an FM frequency and any FM radio in range, for example a car radio, receives it.

| off, the frequency | the confirmation | on the air |
|---|---|---|
| ![Off](screenshots/off.png) | ![Confirm](screenshots/confirm.png) | ![On the air](screenshots/on-air.png) |

*(Screenshots are rendered on a computer with the same code and commands that only simulate the transmitter.)*

Three entries appear in the menu **Modules** after the next start of gothi:

- **FM transmitter**: one screen. **OK** starts and stops, **Left/Right** change the frequency in 100 kHz steps (the phone reports 88.1 to 107.9 MHz), the station name is shown. While it transmits the screen says **ON AIR**.
- **FM station name**: type up to 8 letters on the keyboard (RDS programme service name, what a car radio shows).
- **FM radio text**: type up to 64 characters (RDS radio text).

## Safeguards

- **Every start asks:** "This will transmit on FM. Use it only where it is allowed. Start?" OK = yes, Back = no.
- **Automatic switch-off after 30 minutes.** A small timer is started with the transmitter and it works when gothi is closed; a manual stop cancels it; the screen shows how long is left. Change the time (seconds, 0 = never) or the question in `module.json` (copy the folder to `~/.config/gothi/modules/fmtx/` and edit it there; a folder of the same name in your home replaces the packaged one).
- The package does not raise the power of the transmitter; it only calls `fmtx_client`.

**Use FM transmission only where it is permitted.** The range that the phone reports is a limit of the hardware, not a permission; the rules for unlicensed transmitters differ from country to country.

## Tested and not tested

The test on the phone (`make -C apps/gothi-fmtx test`) never switches the transmitter on. It checks that the modules are found, that the status and the frequency commands of the manifest agree with `fmtx_client`, that the safeguards are in the manifest, and that the RDS name command works (it writes the value that is already there, while the transmitter is off, and puts the exact old value back).

**Not tested:** the actual transmission, the routing of the audio and the reception on a real radio. Those need a receiver and a place where it is allowed; the transmitter has never been switched on in these tests.

Package: `gothi-fmtx`, depends on `gothi (>= 0.9.0)` and `fmtx-middleware`.
