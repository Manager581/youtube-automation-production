from wipes import make
N, SEG, plate = make([(0,75,8),(75,150,0)]+[(150+75*i, 225+75*i, i+1) for i in range(7)]+[(675,870,8)], hard=(1,))
