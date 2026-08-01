"""utils/messagebox_util.py - thin wrapper around tkinter.messagebox
so views don't import tkinter.messagebox directly everywhere."""

from tkinter import messagebox


def show_info(title, message):
    messagebox.showinfo(title, message)


def show_error(title, message):
    messagebox.showerror(title, message)


def show_warning(title, message):
    messagebox.showwarning(title, message)


def ask_yes_no(title, message) -> bool:
    return messagebox.askyesno(title, message)
