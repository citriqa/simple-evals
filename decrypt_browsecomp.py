"""
Script to download and decrypt BrowseComp questions, saving them to a CSV.
"""

import base64
import hashlib
import pandas


def derive_key(password: str, length: int) -> bytes:
    """Derive a fixed-length key from the password using SHA256."""
    hasher = hashlib.sha256()
    hasher.update(password.encode())
    key = hasher.digest()
    return key * (length // len(key)) + key[: length % len(key)]


def decrypt(ciphertext_b64: str, password: str) -> str:
    """Decrypt base64-encoded ciphertext with XOR."""
    encrypted = base64.b64decode(ciphertext_b64)
    key = derive_key(password, len(encrypted))
    decrypted = bytes(a ^ b for a, b in zip(encrypted, key))
    return decrypted.decode()


def main():
    print("Downloading BrowseComp dataset...")
    df = pandas.read_csv(
        "https://openaipublic.blob.core.windows.net/simple-evals/browse_comp_test_set.csv"
    )
    print(f"Downloaded {len(df)} rows.")

    print("Decrypting questions and answers...")
    df["problem"] = df.apply(lambda row: decrypt(row["problem"], row["canary"]), axis=1)
    df["answer"] = df.apply(lambda row: decrypt(row["answer"], row["canary"]), axis=1)

    output_path = "browse_comp_test_set_decrypted.csv"
    df.to_csv(output_path, index=False)
    print(f"Saved decrypted dataset to {output_path}")
    print(f"\nFirst question preview:")
    print(df["problem"].iloc[0][:200])


if __name__ == "__main__":
    main()
