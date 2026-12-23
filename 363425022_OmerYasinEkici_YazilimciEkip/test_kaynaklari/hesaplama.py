def ortalama(sayilar):
    """Boş listede ValueError verir."""
    if not sayilar:
        raise ValueError("Liste bos")
    return sum(sayilar) / len(sayilar)


if __name__ == "__main__":
    print(ortalama([10, 20, 30]))
