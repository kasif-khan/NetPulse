# NetPulse: Python Network Health Checker

NetPulse reads a list of devices from a CSV file, checks each one, and saves a time-stamped report. For every device it:

1. **Pings it**, to see whether the device is alive (ICMP).
2. **Knocks on a TCP port**, to see whether the *service* is running (for example SSH 22, DNS 53, web 80/443), and times the response in milliseconds.
3. **Writes a report** to `report_YYYY-MM-DD_HH-MM.csv`, which opens in Excel.

![NetPulse output](screenshots/03-report-saved.png)

## Why I built it

Checking devices one by one with `ping` and a browser doesn't scale. NetPulse checks the whole list in seconds, and adding a device takes one line in a CSV with no code changes. It also catches something ping alone misses: **a device can be UP while its service is DOWN.**

In my test, my home router answered ping (UP) but port 80 was CLOSED. Ping alone would have reported "all good."

## How to run

Requirements: Python 3 on Windows. It uses only the standard library, so there's nothing to install.

```
python netpulse.py
```

`devices.csv` format:
```
name,ip,port
Google DNS,8.8.8.8,53
Cloudflare DNS,1.1.1.1,443
Home Router,192.168.5.1,80
Fake Device,10.99.99.99,22
```

Sample output:
```
NetPulse report
----------------------------------------
Google DNS 8.8.8.8 UP 53 OPEN16ms
Cloudflare DNS 1.1.1.1 UP 443 OPEN32ms
Home Router 192.168.5.1 UP 80 CLOSED
Fake Device 10.99.99.99 DOWN 22 CLOSED
Saved report_2026-12-13_00-07.csv
```

## How it works

| Piece | What it does |
|---|---|
| `subprocess.run(["ping", "-n", "1", "-w", "1000", ip])` | Runs Windows ping once with a 1-second wait; a reply containing `TTL=` means UP |
| `socket.connect((ip, port))` | Tries a TCP connection (the 3-way handshake); success means the port is OPEN |
| `settimeout(1)` + `try/except` | Gives up after 1 second and reports CLOSED instead of crashing |
| `time.time()` before and after | Measures the response time in ms |
| `csv.DictReader` / `csv.writer` | Reads the device list and writes the report |
| `datetime.now().strftime(...)` | Time-stamps each report file so you build a history |

## Testing

- **Proved UP and DOWN:** a real host (8.8.8.8) reports UP; a fake address (10.99.99.99) reports DOWN. ([screenshot](screenshots/00-down-test.png))
- **Proved OPEN and CLOSED:** DNS and HTTPS ports report OPEN with timing; an unused router port reports CLOSED. ([screenshot](screenshots/02-ping-and-port-report.png))

## Problems I fixed while building it

1. **"No such file or directory":** the terminal was in the wrong folder, the file had no `.py` extension, and it was saved empty. Fixed with `cd`, `ren` and saving.
2. **Only one device printed:** the `print` line was indented under `else`, so it only ran for DOWN devices. In Python, indentation decides which block a line belongs to.

## Next steps

- Run it on a schedule (Windows Task Scheduler) every 5 minutes.
- Email or Teams alert when something goes DOWN.
- Use **Netmiko** to SSH into Cisco devices and pull `show ip interface brief` automatically.

## Skills shown
Python · network automation · ICMP and TCP · CSV reporting · troubleshooting
