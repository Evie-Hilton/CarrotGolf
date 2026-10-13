from PIL import Image
img = Image.open('imp.png')
px = img.load()
str = "["

with open("img.txt", "a") as f:
    f.write("")
    for x in range(124):
        str += "["
        for y in range(124):
            if px[x, y][3] == 0: # check if the alpha is zero => transparency
                str += "0, "
            elif px[x, y][0] == 0: # check if the pixel is black => grass
                str += "1, "
            elif px[x, y][0] == 255: # check if the pixel is white => river
                str += "2, "
            else:                   # otherwise the pixel is gray => wall
                str += "3, "
        str = str[:-2]
        str += "],"
        f.write(str + "\n")
        str = ""
    f.write("]")