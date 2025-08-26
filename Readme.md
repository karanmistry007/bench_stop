## Usage Instructions

1. **Place the Script**
   - Put the `bench_stop.py` script in the root directory of your bench installation folder.
   - This folder must contain the `apps`, `sites`, and `config` directories.
2. **Verify Prerequisites**
   - Ensure you have `python3` installed and accessible from your terminal.
   - Ensure bench runs with proper Redis configurations (`redis_cache.conf`, `redis_queue.conf`, `redis_socketio.conf`) inside the `config` folder.
   - Ensure your sites have valid `site_config.json` files inside the `sites` directory.
3. **Stop Bench Services**

Run this command from within the **bench root folder** where the script is located.

```bash
python3 bench_stop.py
```

4. **What Happens Next?**
   - The script will scan configuration files for Redis and site ports.
   - It attempts to **gracefully shutdown Redis services** on detected ports.
   - If services don’t shut down gracefully, it **force kills processes** occupying those ports.
   - On success, your bench environment will be _fully stopped_ and safe for restart or other maintenance.
5. **Restart the Bench (Optional)**

After the bench is stopped using the script, you can start your bench normally using:

```bash
bench start
```

---

### Example Session Transcript

```bash
$ python3 bench_stop.py
Scanning Redis configs in /home/user/bench/config
Redis ports found: [11000, 12000, 13000]
Scanning sites in /home/user/bench/sites
Site ports found: [8000, 9000]
Stopping bench services on ports: [8000, 9000, 11000, 12000, 13000]
Port 11000 is in use. Attempting graceful shutdown...
Force killing any process using port 11000...
Checked port 11000.
...
Bench stopped successfully.

$ bench start
```

---

### Notes

- Run the script **only from the bench root folder** to ensure all paths resolve correctly.
- The script will handle all Redis-related ports and site webserver/socketio ports based on your current bench configuration — no manual editing needed.
- Designed for Linux and Unix-like systems. For Windows, the kill commands may need customization.
- Use with caution in multi-user or multi-application environments to avoid accidentally killing unrelated processes on overlapped ports.
