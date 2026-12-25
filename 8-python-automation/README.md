# 8. Automation with Python

## Scenario

An allow list decides which addresses can reach restricted content. When a contract ends or a device is lost, its address has to be removed. Doing it by hand produces two kinds of error: leaving an address that should not be there and deleting one that should.

| File | Content |
|---|---|
| [`allow_list.py`](allow_list.py) | The program. It only uses the standard library |
| [`allow_list.txt`](allow_list.txt) | Example list with eight entries |
| [`revoked.txt`](revoked.txt) | Addresses to remove, with the reason |
| [`test_allow_list.py`](../tests/test_allow_list.py) | Tests |

## Use

```bash
python allow_list.py allow_list.txt --remove revoked.txt --dry-run
```

```text
removed: 10.20.0.24/32
removed: 192.0.2.77/32
removed: 198.51.100.0/28
needs a decision: 10.20.1.0/24
not in the list: 203.0.113.9/32
entries: 8 -> 5 (dry run)
```

Without `--dry-run`, the file is updated.

## How it works

![Flow of the allow list update](../assets/diagram-allow-list.svg)

### Step 1. Read and validate

Each line becomes a network through the module `ipaddress`. An invalid line, such as `192.0.2.999`, stops the program before anything is changed.

### Step 2. Compare networks, not text

A first version of this exercise went through the list and removed each match:

```python
for address in allowed:
    if address in revoked:
        allowed.remove(address)
```

It works with some lists and fails with others. When an address is removed, the rest move one place and the loop skips the next one, so **the second of two consecutive addresses is not removed**. In an access list, that is an address that keeps its access. The program builds a new list instead, and a test covers this case.

Comparing networks also solves two situations that text does not:

| Situation | Result |
|---|---|
| `198.51.100.0/24` is revoked and the list contains `198.51.100.0/28` | Removed, because it is inside |
| `10.20.1.57` is revoked and the list contains the complete office `10.20.1.0/24` | Kept and reported: a person has to decide |

### Step 3. Write in one operation

The new list is written to a temporary file that then replaces the original. If the computer stops halfway, the previous list is still complete. The permissions of the file are kept.

### Step 4. Report

The exit code allows using it from another program: 0 if everything is complete, 1 if something needs a decision and 2 if there was an error and nothing changed.

## Tests

```bash
python -m pytest tests/test_allow_list.py
```
