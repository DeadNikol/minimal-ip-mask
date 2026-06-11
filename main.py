import random

def generate_two_random_ipv4():
    """Возвращает два случайных IPv4-адреса в виде строк (например, '192.168.1.1')."""
    ip1 = ".".join(str(random.randint(0, 255)) for _ in range(4))
    ip2 = ".".join(str(random.randint(0, 255)) for _ in range(4))
    return ip1, ip2

def generate_two_random_ipv6():
    """Возвращает два случайных полных (без сокращений '::') IPv6-адреса."""
    def rand_ipv6():
        parts = [f"{random.randint(0, 0xffff):04x}" for _ in range(8)]
        return ":".join(parts)
    return rand_ipv6(), rand_ipv6()

def is_valid_ipv4(ip_str: str) -> bool:
    """Проверяет, является ли строка корректным IPv4-адресом."""
    if not isinstance(ip_str, str) or not ip_str:
        return False
    parts = ip_str.split(".")
    if len(parts) != 4:
        return False
    for part in parts:
        if not part:
            return False
        if not part.isdigit():
            return False
        if len(part) > 1 and part[0] == "0":
            return False
        num = int(part)
        if num < 0 or num > 255:
            return False
    return True

def is_valid_ipv6(ip_str: str) -> bool:
    """Проверяет, является ли строка корректным IPv6-адресом."""
    if not isinstance(ip_str, str) or not ip_str:
        return False

    if ip_str.count("::") > 1:
        return False

    if "::" in ip_str:
        temp = ip_str.replace("::", ":!:")
        parts = temp.split(":")
        existing = [p for p in parts if p != "!"]
        existing_len = len(existing)
        if existing_len > 7:
            return False
        missing = 8 - existing_len
        idx = parts.index("!")
        left = parts[:idx]
        right = parts[idx+1:]
        left = [p for p in left if p]
        right = [p for p in right if p]
        groups = left + ["0"] * missing + right
        if len(groups) != 8:
            return False
    else:
        groups = ip_str.split(":")
        if len(groups) != 8:
            return False

    for g in groups:
        if not 1 <= len(g) <= 4:
            return False
        for ch in g:
            if ch.lower() not in "0123456789abcdef":
                return False
    return True


def ipv4_to_int(ip_str: str) -> int:
    """Превращает IPv4-адрес в 32-битное целое число."""
    parts = ip_str.split(".")
    num = 0
    for part in parts:
        num = (num << 8) + int(part)
    return num

def int_to_ipv4(num: int) -> str:
    """Превращает 32-битное целое обратно в строку IPv4."""
    parts = [(num >> (8 * i)) & 0xFF for i in range(3, -1, -1)]
    return ".".join(str(p) for p in parts)

def ipv6_to_int(ip_str: str) -> int:
    """Превращает IPv6-адрес в 128-битное целое число."""
    if "::" in ip_str:
        temp = ip_str.replace("::", ":!:")
        parts = temp.split(":")
        existing = [p for p in parts if p != "!"]
        missing = 8 - len(existing)
        idx = parts.index("!")
        left = [p for p in parts[:idx] if p]
        right = [p for p in parts[idx+1:] if p]
        groups = left + ["0"] * missing + right
    else:
        groups = ip_str.split(":")

    num = 0
    for g in groups:
        num = (num << 16) + int(g, 16)
    return num

def int_to_ipv6_full(num: int) -> str:
    """Превращает 128-битное число в полную IPv6-строку (без сокращений)."""
    parts = []
    for i in range(7, -1, -1):
        part = (num >> (16 * i)) & 0xFFFF
        parts.append(f"{part:04x}")
    return ":".join(parts)

def find_minimal_mask(ip1: str, ip2: str) -> str:
    """
    Принимает два IP-адреса (IPv4 или IPv6).
    Если оба корректны и одной версии, возвращает:
      - для IPv4: маску в точечной нотации (например, '255.255.255.0')
      - для IPv6: длину префикса в формате '/N' (например, '/64')
    Если адреса разных версий или некорректны – выбрасывает ValueError.
    """
    v4_1, v4_2 = is_valid_ipv4(ip1), is_valid_ipv4(ip2)
    v6_1, v6_2 = is_valid_ipv6(ip1), is_valid_ipv6(ip2)

    if v4_1 and v4_2:
        num1 = ipv4_to_int(ip1)
        num2 = ipv4_to_int(ip2)
        total_bits = 32
    elif v6_1 and v6_2:
        num1 = ipv6_to_int(ip1)
        num2 = ipv6_to_int(ip2)
        total_bits = 128
    else:
        raise ValueError("Адреса должны быть оба IPv4 или оба IPv6 и корректны.")

    xor = num1 ^ num2
    if xor == 0:
        prefix_len = total_bits
    else:
        prefix_len = total_bits - xor.bit_length()

    if total_bits == 32:
        if prefix_len == 0:
            mask_int = 0
        else:
            mask_int = ((1 << prefix_len) - 1) << (32 - prefix_len)
        return int_to_ipv4(mask_int)

    return f"/{prefix_len}"


if __name__ == "__main__":
    print("Примеры IPv4:")
    ip4_1, ip4_2 = generate_two_random_ipv4()
    print(f"\t{ip4_1} и {ip4_2}")
    print(f"\tМинимальная маска: {find_minimal_mask(ip4_1, ip4_2)}")

    print("\nПримеры IPv6:")
    ip6_1, ip6_2 = generate_two_random_ipv6()
    print(f"\t{ip6_1} и \n\t{ip6_2}")
    print(f"\tМинимальная маска: {find_minimal_mask(ip6_1, ip6_2)}")

    print("\nРучной тест (IPv4): 192.168.1.1 и 192.168.1.2")
    print(f"\tМаска: {find_minimal_mask('192.168.1.1', '192.168.1.2')}")
    print("Ручной тест (IPv6): 2001:db8::1 и 2001:db8::2")
    print(f"\tМаска: {find_minimal_mask('2001:db8::1', '2001:db8::2')}")
