# Source - https://stackoverflow.com/q/21840133
# Posted by dln385, modified by community. See post 'Timeline' for change history
# Retrieved 2026-02-19, License - CC BY-SA 3.0

import tkinter
label = tkinter.Label(text='Text on the screen', font=('Times','30'), fg='black', bg='white')
label.master.overrideredirect(True)
label.master.geometry("+250+250")
label.master.lift()
label.master.wm_attributes("-topmost", True)
label.master.wm_attributes("-disabled", True)
label.master.wm_attributes("-transparentcolor", "white")
label.master.bind("<Escape>", lambda e: label.master.destroy())

label.pack()

label.mainloop()
