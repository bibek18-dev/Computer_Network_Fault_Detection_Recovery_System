
import socket
import time


def check_device(host, port=443, timeout=3):
    """
    Check whether a network device or server
    accepts a TCP connection.
    """

    start_time = time.perf_counter()

    try:
        with socket.create_connection(
            (host, int(port)),
            timeout=float(timeout)
        ):
            response_time = (
                time.perf_counter() - start_time
            ) * 1000

            return {
                "host": host,
                "port": int(port),
                "status": "ONLINE",
                "response_time": round(response_time, 2),
                "message": "Connection successful"
            }

    except socket.gaierror:
        return {
            "host": host,
            "port": int(port),
            "status": "OFFLINE",
            "response_time": None,
            "message": "Hostname could not be resolved"
        }

    except (socket.timeout, TimeoutError):
        return {
            "host": host,
            "port": int(port),
            "status": "OFFLINE",
            "response_time": None,
            "message": "Connection timed out"
        }

    except OSError as error:
        return {
            "host": host,
            "port": int(port),
            "status": "OFFLINE",
            "response_time": None,
            "message": str(error)
        }


def check_with_retries(host, port=443, retries=2, timeout=3):
    """
    Retry failed network connections.
    retries=2 means two additional attempts.
    """

    attempts = 0
    result = None

    for attempt in range(retries + 1):

        attempts += 1

        result = check_device(
            host,
            port,
            timeout
        )

        if result["status"] == "ONLINE":
            break

        if attempt < retries:
            time.sleep(1)

    result["attempts"] = attempts

    if result["status"] == "ONLINE":
        result["recovery_message"] = (
            "Connection available"
        )
    else:
        result["recovery_message"] = (
            "Device remained offline after retry attempts"
        )

    return result
