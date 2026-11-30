#! /usr/bin/env python3

import sys
from PIL import Image, ImageDraw, ImageFont

"""
Scales from m bits to n bits.
Assumes v is an unsigned m-bit value.
"""
def scalebits(m, n, v):
    vv = v
    mm = m
    while mm < n:
        vv <<= m
        vv |= v
        mm += m
    return vv >> (mm - n)

def ia88_to_ia44(raw):
    l = []
    for i in range(0, len(raw), 2):
        intensity = scalebits(8, 4, raw[i])
        alpha = scalebits(8, 4, raw[i+1])
        byte = (intensity << 4) | alpha
        l.append(byte)
    return bytes(l)

class TheNewTetrisFont:
    def __init__(self, font=None, chars=None, stroke_w=None):
        self.font = font
        self.chars = chars
        self.stroke_w = stroke_w

        bboxes = {c: font.getbbox(c, anchor='ls', stroke_width=stroke_w) for c in chars}
        min_top = min(b[1] for b in bboxes.values())  # Highest ascent (negative)
        max_bottom = max(b[3] for b in bboxes.values())  # Lowest descent (positive)
        max_width = max(b[2] - b[0] for b in bboxes.values())

        self.char_height = max_bottom - min_top
        self.baseline_y = -min_top
        self.font_width = max_width + 1

    def draw_char(self, draw, x, y, char, fill, stroke_fill):
        bbox = self.font.getbbox(char, anchor='ls', stroke_width=self.stroke_w)  # (left, top, right, bottom)
        #ink_width = bbox[2] - bbox[0]
        #ink_height = bbox[3] - bbox[1]
        #print(f"'{char}' -> BBox: {bbox}, Ink Width: {ink_width}px, Ink Height: {ink_height}px")
        draw.text((x - bbox[0], y + self.baseline_y), char, anchor='ls', stroke_width=self.stroke_w, font=self.font, fill=fill, stroke_fill=stroke_fill)
        return bbox[2] - bbox[0]

    def draw_text(self, draw, x, y, text, fill, stroke_fill):
        x_old = x
        for char in text:
            x += self.draw_char(draw, x, y, char, fill, stroke_fill)
        return x - x_old

    def get_text_width(self, text):
        width = 0
        for char in text:
            bbox = self.font.getbbox(char, anchor='ls', stroke_width=self.stroke_w)  # (left, top, right, bottom)
            width += bbox[2] - bbox[0]
        return width

    def update_cropbox(self, cropbox, x, y, text):
        width = self.get_text_width(text)
        left, top, right, bottom = x, y, x + width, y + self.char_height
        if cropbox is not None:
            if cropbox[0] < left:   left   = cropbox[0]
            if cropbox[1] < top:    top    = cropbox[1]
            if cropbox[2] > right:  right  = cropbox[2]
            if cropbox[3] > bottom: bottom = cropbox[3]
        return width, (left, top, right, bottom)

class TheNewTetrisFontImage:
    def __init__(self, fonts=None):
        self.font_a = fonts[0]
        self.font_b = fonts[1]
        self.font_c = fonts[2]
        self.font_d = fonts[3]

    def make_font_a(self):
        img = Image.new('LA', (self.font_a.font_width, self.font_a.char_height * len(self.font_a.chars)), (0, 0))
        draw = ImageDraw.Draw(img)

        y = 0
        for i in range(len(self.font_a.chars)):
            c = self.font_a.chars[i]

            w = self.font_a.draw_char(draw, 0, y, c, (0xFF, 0xFF), (0, 0xFF))
            draw.line([(w, y), (self.font_a.font_width - 1, y)], fill=(0xFF, 0x80), width=1)

            y += self.font_a.char_height

        img.save('font_a.png')

    def make_font_b(self):
        img = Image.new('LA', (self.font_b.font_width, self.font_b.char_height * len(self.font_b.chars)), (0, 0))
        draw = ImageDraw.Draw(img)

        y = 0
        for i in range(len(self.font_b.chars)):
            c = self.font_b.chars[i]

            if i == 45:
                draw.rectangle([0, y, self.font_b.font_width - 1, y + self.font_b.char_height - 1], fill=(0xFF, 0xFF))
            else:
                w = self.font_b.draw_char(draw, 0, y, c, (0xFF, 0xFF), (0, 0xFF))
                draw.line([(w, y), (self.font_b.font_width - 1, y)], fill=(0xFF, 0x80), width=1)

            y += self.font_b.char_height

        img.save('font_b.png')

    def make_font_c(self):
        img = Image.new('LA', (self.font_c.font_width, self.font_c.char_height * len(self.font_c.chars)), (0, 0))
        draw = ImageDraw.Draw(img)

        y = 0
        for i in range(len(self.font_c.chars)):
            c = self.font_c.chars[i]

            if i == 43:
                draw.point((self.font_c.font_width - 1, y), fill=(0xFF, 0x80))
            else:
                w = self.font_c.draw_char(draw, 0, y, c, (0xFF, 0xFF), (0, 0xFF))
                if i == 45:
                    pass
                else:
                    draw.line([(w, y), (self.font_c.font_width - 1, y)], fill=(0xFF, 0x80), width=1)

            y += self.font_c.char_height


        #raw = ia88_to_ia44(img.tobytes())
        #open('font_c.bin', 'wb').write(raw)
        # $ hexdump -v -e '13/1 " %02X" "\n"' font_c.bin | head -12

        img.save('font_c.png')

    def make_font_d(self):
        img = Image.new('LA', (self.font_d.font_width, self.font_d.char_height * len(self.font_d.chars)), (0, 0))
        draw = ImageDraw.Draw(img)

        y = 0
        for i in range(len(self.font_d.chars)):
            c = self.font_d.chars[i]

            if i == 0:
                pass
            else:
                w = self.font_d.draw_char(draw, 0, y, c, (0xFF, 0xFF), (0, 0xFF))
                draw.line([(w, y), (self.font_d.font_width - 1, y)], fill=(0xFF, 0x80), width=1)

            y += self.font_d.char_height

        img.save('font_d.png')

    def _make_a_accept(self, x=0, y=0, cropbox=None, draw=None):
        if draw is None:
            _, cropbox = self.font_b.update_cropbox(cropbox, x, y, 'A')
        else:
            self.font_b.draw_char(draw, x, y, 'A', (0x7F, 0x7F, 0xFF, 0xFF), (0, 0, 0, 0xFF))
        x += self.font_b.font_width
        y += 1
        if draw is None:
            w, cropbox = self.font_c.update_cropbox(cropbox, x, y, 'ACCEPT')
        else:
            w = self.font_c.draw_text(draw, x, y, 'ACCEPT', (0xFF, 0xFF, 0xFF, 0xFF), (0, 0, 0, 0xFF))
        x += w
        y -= 1

        if draw is None:
            return x, y, cropbox
        else:
            return x, y

    def make_a_accept(self):
        _, _, cropbox = self._make_a_accept()

        img = Image.new('RGBA', (cropbox[2], cropbox[3]), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        self._make_a_accept(draw=draw)

        cropped_img = img.crop(cropbox)
        cropped_img.save('a_accept.png')

    def _make_b_back(self, x=0, y=0, cropbox=None, draw=None):
        if draw is None:
            _, cropbox = self.font_b.update_cropbox(cropbox, x, y, 'B')
        else:
            self.font_b.draw_char(draw, x, y, 'B', (0x7F, 0xFF, 0x7F, 0xFF), (0, 0, 0, 0xFF))
        x += self.font_b.font_width
        y += 1
        if draw is None:
            w, cropbox = self.font_c.update_cropbox(cropbox, x, y, 'BACK')
        else:
            w = self.font_c.draw_text(draw, x, y, 'BACK', (0xFF, 0xFF, 0xFF, 0xFF), (0, 0, 0, 0xFF))
        x += w
        y -= 1

        if draw is None:
            return x, y, cropbox
        else:
            return x, y

    def make_a_accept_b_back(self):
        x, y, cropbox = self._make_a_accept()
        x += self.font_b.font_width
        _, _, cropbox = self._make_b_back(x=x, y=y, cropbox=cropbox)

        img = Image.new('RGBA', (cropbox[2], cropbox[3]), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        x, y = self._make_a_accept(draw=draw)
        x += self.font_b.font_width
        self._make_b_back(x=x, y=y, draw=draw)

        cropped_img = img.crop(cropbox)
        cropped_img.save('a_accept_b_back.png')

def new_font(font_file, font_size, stroke_w, chars):
    font = ImageFont.truetype(font_file, size=font_size)
    return TheNewTetrisFont(font=font, chars=chars, stroke_w=stroke_w)

# https://fontmeme.com/glyphs/37627f2/
# \u2190 | leftwards arrow | backspace
# \u21b5 | downwards arrow with corner leftwards | enter (OK)

def new_font_a(font_file, font_size, stroke_w):
    chars = list("0123456789:%?'() ABCDEFGHIJKLMNOPQRSTUVWXYZ   ")
    chars[16] = '_'
    chars[43] = '\u2190'
    chars[44] = '\u21b5'
    return new_font(font_file, font_size, stroke_w, chars)

def new_font_b(font_file, font_size, stroke_w):
    chars = list("0123456789:%?'() ABCDEFGHIJKLMNOPQRSTUVWXYZ   ")
    chars[43] = '\u2190'
    chars[44] = '\u21b5'
    return new_font(font_file, font_size, stroke_w, chars)

def new_font_c(font_file, font_size, stroke_w):
    chars = list("0123456789:%?'() ABCDEFGHIJKLMNOPQRSTUVWXYZ   ")
    chars[44] = ','
    chars[45] = '.'
    return new_font(font_file, font_size, stroke_w, chars)

def new_font_d(font_file, font_size, stroke_w):
    chars = list(" 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ!\"#'*+,-./:=?@")
    return new_font(font_file, font_size, stroke_w, chars)

def main():
    default_font_file = '/usr/share/fonts/urw-base35/C059-Bold.otf'
    default_stroke_w = 1
    default_font_a_size = 19
    default_font_b_size = 13
    default_font_cd_size = 10

    font_a = new_font_a(default_font_file, default_font_a_size, default_stroke_w)
    font_b = new_font_b(default_font_file, default_font_b_size, default_stroke_w)
    font_c = new_font_c(default_font_file, default_font_cd_size, default_stroke_w)
    font_d = new_font_d(default_font_file, default_font_cd_size, default_stroke_w)

    font_image = TheNewTetrisFontImage((font_a, font_b, font_c, font_d))

    if len(sys.argv) < 2:
        print('Specify either font_a, font_b, font_c, font_d, a_accept, or a_accept_b_back', file=sys.stderr)
        sys.exit(1)

    arg = sys.argv[1]
    if arg == 'font_a':
        font_image.make_font_a()
    elif arg == 'font_b':
        font_image.make_font_b()
    elif arg == 'font_c':
        font_image.make_font_c()
    elif arg == 'font_d':
        font_image.make_font_d()
    elif arg == 'a_accept':
        font_image.make_a_accept()
    elif arg == 'a_accept_b_back':
        font_image.make_a_accept_b_back()
    else:
        print('Specify either font_a, font_b, font_c, font_d, a_accept, or a_accept_b_back', file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()

"""
font_a
16 | underline
43 | backspace
44 | enter (OK)
45 | space

font_b
16 | space
43 | backspace
44 | enter (OK)
45 | 0xFF everywhere including the width marker

font_c
16 | space
43 | blank with width marker in last column only
44 | comma
45 | period with no width marker

font_d
0 | blank with no width marker
"""
