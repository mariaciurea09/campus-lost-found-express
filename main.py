import tkinter as tk
from app_controller import CampusLostFoundController
from gui_app import CampusLostFoundGUI

def main():
    controller = CampusLostFoundController()
    controller.initialize_system()

    root = tk.Tk()
    CampusLostFoundGUI(root, controller)
    root.mainloop()

if __name__ == "__main__":
    main()