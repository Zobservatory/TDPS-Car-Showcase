"""Independent illustration of an active-low reflectance array. No device I/O."""


def decode(raw):
    if not 0 <= raw <= 255:
        raise ValueError("Expected an eight-bit reading")
    return tuple(int(bit == "0") for bit in format(raw, "08b"))


def describe(raw):
    hits = [index for index, bit in enumerate(decode(raw)) if bit]
    pattern = "".join("#" if bit else "." for bit in decode(raw))
    offset = sum(hits) / len(hits) - 3.5 if hits else None
    return pattern, offset


def check():
    for value in range(256):
        active = decode(value)
        assert len(active) == 8
        assert sum(active) == 8 - value.bit_count()
        assert sum((1 - hit) << (7 - i) for i, hit in enumerate(active)) == value
    assert describe(255) == ("........", None)
    assert describe(127) == ("#.......", -3.5)
    assert describe(231) == ("...##...", 0)
    assert describe(254) == (".......#", 3.5)


if __name__ == "__main__":
    check()
    print("256 byte patterns verified")
    for sample in [127, 231, 254, 255]:
        print(hex(sample), *describe(sample))
