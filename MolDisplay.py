import molecule
import os

header = """<svg version="1.1" width="1000" height="1000" xmlns="http://www.w3.org/2000/svg">"""
footer = """</svg>"""
offsetx = 500
offsety = 500

class Atom():
    atom = molecule.atom('X', 0, 0, 0)
    z = 0

    def __init__(self, c_atom):
        self.atom = c_atom
        self.z = c_atom.z

    def __str__(self):
        return("%c, %f, %f, %f\n" % (self.atom.element, self.atom.x, self.atom.y, self.atom.z))

    def svg(self):
        return(' <circle cx="%.2f" cy="%.2f" r="%d" fill="url(#%s)"/>\n' % ((self.atom.x * 100.0) + offsetx,
            (self.atom.y * 100.0) + offsety, radius[self.atom.element], element_name[self.atom.element]))

class Bond():
    bond = None
    z = 0
    def __init__(self, c_bond):
        self.bond = c_bond
        self.z = c_bond.z

    def __str__(self):
        return("%f, %f, %f, %f, %f, %f, %f, %f, %f, %f\n" % (self.bond.a1, self.bond.a2, self.bond.x1,
               self.bond.y1, self.bond.x2, self.bond.y2, self.bond.z, self.bond.dx, self.bond.dy,
               self.bond.len))

    def svg(self):
        return(' <polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="green"/>\n' %
                ((self.bond.x1 * 100.0) + offsetx + (self.bond.dy * 10),  (self.bond.y1 * 100.0) + offsety + (self.bond.dx * 10),
                (self.bond.x1 * 100.0) + offsetx - (self.bond.dy * 10),  (self.bond.y1 * 100.0) + offsety - (self.bond.dx * 10),
                (self.bond.x2 * 100.0) + offsetx - (self.bond.dy * 10),  (self.bond.y2 * 100.0) + offsety - (self.bond.dx * 10),
                (self.bond.x2 * 100.0) + offsetx + (self.bond.dy * 10),  (self.bond.y2 * 100.0) + offsety + (self.bond.dx * 10)))

class Molecule(molecule.molecule):
    def __str__(self):
        ret = ''

        for x in range(self.atom_no):
            a = Atom(self.get_atom(x))
            ret = ret + str(a)

        for y in range(self.bond_no):
            b = Bond(self.get_bond(y))
            ret = ret + str(b)

        return ret

    def svg(self):
        ret = header

        a1 = 0
        b1 = 0

        az = 0
        bz = 1

        while az != bz:

            if a1 == self.atom_no:
                az = 1000000000
            else:
                a = Atom(self.get_atom(a1))
                az = a.z

            if b1 == self.bond_no:
                bz = 1000000000
            else:
                b = Bond(self.get_bond(b1))
                bz = b.z

            if az < bz:
                ret = ret + "%s" % (a.svg())
                a1 += 1
                if a1 == self.atom_no:
                    az = 1000000000
                else:
                    a = Atom(self.get_atom(a1))
                    az = a.z

            if az > bz:
                ret = ret + "%s" % (b.svg())
                b1 += 1
                if b1 == self.bond_no:
                    bz = 1000000000
                else:
                    b = Bond(self.get_bond(b1))
                    bz = b.z
                   
        ret = ret + footer 
        return ret
    
    def parse(self, file_obj):
        line_arr = []
        
        while len(line_arr) < 2:
            line_arr = file_obj.readline()
            line_arr = ' '.join(line_arr.split())
            line_arr = line_arr.split(" ") 
            
        atom_i = int(line_arr[0])
        bond_i = int(line_arr[1])
        
        for i in range(atom_i):
            line_arr = file_obj.readline()
            line_arr = ' '.join(line_arr.split())
            line_arr = line_arr.split(" ")
            self.append_atom(line_arr[3], float(line_arr[0]), float(line_arr[1]), float(line_arr[2]))
            
        for i in range(bond_i):
            line_arr = file_obj.readline()
            line_arr = ' '.join(line_arr.split())
            line_arr = line_arr.split(" ")
            self.append_bond(int(line_arr[0]) - 1, int(line_arr[1]) - 1, int(line_arr[2]))
