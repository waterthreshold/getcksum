from pathlib import Path
import tempfile
import unittest

from getcksum.model import ByteChecksumModel


class TestByteChecksumModel(unittest.TestCase):
    def test_leading_zeros_and_hex_format(self) -> None:
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(bytes([0x01] * 10))  # sum = 10 = 0x0000000A
            path = Path(tmp.name)

        try:
            model = ByteChecksumModel(chunk_size=4)
            model.set_file_path(str(path))
            target = model.validate_target()
            result = model.compute_checksum(target)
            self.assertEqual(result, "0X0000000A")
        finally:
            path.unlink(missing_ok=True)

    def test_unsigned_byte_accumulation(self) -> None:
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(bytes([0xFF, 0x01]))  # 255 + 1 = 256 = 0x00000100
            path = Path(tmp.name)

        try:
            model = ByteChecksumModel()
            progress_updates: list[int] = []
            result = model.compute_checksum(path, on_progress=progress_updates.append)
            self.assertEqual(result, "0X00000100")
            self.assertEqual(progress_updates[-1], 100)
        finally:
            path.unlink(missing_ok=True)

    def test_missing_file_raises_file_not_found(self) -> None:
        model = ByteChecksumModel()
        model.set_file_path("C:\\nonexistent_path_12345\\missing.bin")
        with self.assertRaises(FileNotFoundError):
            model.validate_target()


if __name__ == "__main__":
    unittest.main()
