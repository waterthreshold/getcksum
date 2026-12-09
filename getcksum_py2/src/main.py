import tkinter as tk

from getcksum.controller import ChecksumController
from getcksum.model import ByteChecksumModel
from getcksum.view import ChecksumView

def main() -> None:
    root = tk.Tk()
    model = ByteChecksumModel()
    view = ChecksumView(root)
    ChecksumController(model, view)
    root.mainloop()


if __name__ == "__main__":
    main()