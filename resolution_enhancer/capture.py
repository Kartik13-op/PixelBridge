def grab_frame(sct, rect):
    return sct.grab({"left": rect.left, "top": rect.top, "width": rect.width, "height": rect.height})

