
from network_monitor import check_device, check_with_retries


print("=" * 50)
print("NETGUARD NETWORK MONITORING TEST")
print("=" * 50)


# Test 1: Google
print("\nTEST 1: Google Connectivity")

result = check_device("google.com", 443)

print(result)


# Test 2: Cloudflare
print("\nTEST 2: Cloudflare Connectivity")

result = check_device("1.1.1.1", 443)

print(result)


# Test 3: Invalid hostname
print("\nTEST 3: Invalid Hostname")

result = check_device(
    "invalid-host.invalid",
    443
)

print(result)


# Test 4: Automatic retry
print("\nTEST 4: Automatic Recovery Retry")

result = check_with_retries(
    "invalid-host.invalid",
    443,
    retries=2
)

print(result)


print("\n" + "=" * 50)
print("TESTING COMPLETED")
print("=" * 50)
