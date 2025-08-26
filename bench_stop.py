#!/usr/bin/env python3

import os
import socket
import errno
import time
import platform
import json
import glob


def read_redis_ports(config_dir="./config"):
    """
    Reads all redis_*.conf files from the given config directory
    and extracts the 'port' values.

    Args:
        config_dir (str): Path to the configuration directory.

    Returns:
        list[int]: A list of unique Redis port numbers found in config files.
    """
    ports = []
    # ? Glob all files starting with redis_ and ending with .conf
    for conf_file in glob.glob(os.path.join(config_dir, "redis_*.conf")):
        try:
            with open(conf_file) as f:
                for line in f:
                    if line.strip().startswith("port"):
                        port = int(line.strip().split()[1])
                        ports.append(port)
                        break  # Stop reading file after port is found
        except Exception as e:
            print(f"Warning: Could not read {conf_file}: {e}")

    # ? Return unique ports
    return list(set(ports))


def read_site_ports(sites_dir="./sites"):
    """
    Reads 'site_config.json' for each site inside the sites directory
    and extracts webserver_port and socketio_port values.

    Args:
        sites_dir (str): Path to the sites directory.

    Returns:
        list[int]: A list of webserver and socketio ports found across all sites.
    """
    ports = []
    if not os.path.isdir(sites_dir):
        print(f"Warning: {sites_dir} not found or not a directory.")
        return ports

    # Iterate over all site folders
    for site_name in os.listdir(sites_dir):
        site_config_path = os.path.join(sites_dir, site_name, "site_config.json")

        if os.path.isfile(site_config_path):
            try:
                with open(site_config_path) as f:
                    data = json.load(f)
                    # Extract ports if present
                    if "webserver_port" in data:
                        ports.append(int(data["webserver_port"]))
                    if "socketio_port" in data:
                        ports.append(int(data["socketio_port"]))
            except Exception as e:
                print(f"Warning: Could not read {site_config_path}: {e}")

    # ? Return unique ports
    return list(set(ports))


def stop_port(port, is_linux):
    """
    Attempts to stop services running on a specific port.

    Procedure:
    1. Tries to bind to the port; if it succeeds, port is free.
    2. If port is in use, sends 'shutdown' command via redis-cli
        (only if port is likely a Redis port, configurable).
    3. Waits briefly to allow graceful shutdown.
    4. Force kills any remaining process using the port.

    Args:
        port (int): Port number to stop.
        is_linux (bool): True if running on Linux, False otherwise.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        # ? Try to bind to check if port is free
        sock.bind(("127.0.0.1", port))
        print(f"Port {port} is not in use.")
    except socket.error as e:
        if e.errno == errno.EADDRINUSE:
            print(f"Port {port} is in use. Attempting graceful shutdown...")
            # ? Send Redis SHUTDOWN if port resembles typical Redis port range
            if 1100 <= port <= 14000:
                os.system(
                    f"echo 'shutdown' | redis-cli -h 127.0.0.1 -p {port} 2>/dev/null"
                )
                time.sleep(1)

            # ? Force kill remaining processes occupying the port
            if is_linux:
                print(f"Force killing any process using port {port}...")
                os.system(f"fuser {port}/tcp -k")
            else:
                print(f"Force killing any process using port {port} on non-Linux OS...")
                os.system(
                    f"lsof -i tcp:{port} | grep -v PID | awk '{{print $2}}' | xargs kill"
                )
        else:
            print(f"Socket error on port {port}: {e}")
    finally:
        sock.close()
        print(f"Checked port {port}.")


def main():
    """
    Main function to dynamically detect bench-related service ports
    and stop all related services gracefully.

    Steps:
    - Detect Redis ports from config files.
    - Detect webserver and socketio ports from site configs.
    - Attempt to stop all detected ports.
    """
    # ? Assume current directory is bench root
    bench_path = os.path.abspath(".")
    is_linux = "Linux" in platform.system()

    print(f"Scanning Redis configs in {os.path.join(bench_path, 'config')}")
    redis_ports = read_redis_ports(os.path.join(bench_path, "config"))
    print(f"Redis ports found: {redis_ports}")

    print(f"Scanning sites in {os.path.join(bench_path, 'sites')}")
    site_ports = read_site_ports(os.path.join(bench_path, "sites"))
    print(f"Site ports found: {site_ports}")

    all_ports = list(set(redis_ports + site_ports))

    if not all_ports:
        print("No ports found to stop. Are you sure this is a valid bench folder?")
        return

    print(f"Stopping bench services on ports: {all_ports}")

    for port in all_ports:
        stop_port(port, is_linux)

    print("Bench stopped successfully.")


if __name__ == "__main__":
    main()
