import molecule
import MolDisplay
import sqlite3
import os

table_col = {   'Elements':     '(ELEMENT_NO, ELEMENT_CODE, ELEMENT_NAME, COLOUR1, COLOUR2, COLOUR3, RADIUS)',
                'Atoms':        '(ATOM_ID, ELEMENT_CODE, X, Y, Z)',
                'Bonds':        '(BOND_ID, A1, A2, EPAIRS)',
                'Molecules':    '(MOLECULE_ID, NAME)',
                'MoleculeAtom': '(MOLECULE_ID, ATOM_ID)',
                'MoleculeBond': '(MOLECULE_ID, BOND_ID)',
                
            }

class Database():
    
    def __init__(self, reset=False):
        if (reset == True):
            os.remove('molecules.db')
            
        self.conn = sqlite3.connect('molecules.db')
        self.atom_id = 0
        self.bond_id = 0
        self.molecule_id = 0
        
    def create_tables(self):
        
        self.conn.execute("""CREATE TABLE IF NOT EXISTS Elements
                             (ELEMENT_NO    INTEGER NOT NULL,
                              ELEMENT_CODE  VARCHAR(3) NOT NULL,
                              ELEMENT_NAME  VARCHAR(32) NOT NULL,
                              COLOUR1       CHAR(6) NOT NULL,
                              COLOUR2       CHAR(6) NOT NULL,
                              COLOUR3       CHAR(6) NOT NULL,
                              RADIUS        DECIMAL(3) NOT NULL,
                              PRIMARY KEY (ELEMENT_NAME) );""")
        
        self.conn.execute("""CREATE TABLE IF NOT EXISTS Atoms
                             (ATOM_ID       INTEGER NOT NULL,
                              ELEMENT_CODE  VARCHAR(3) NOT NULL,
                              X             DECIMAL(7,4) NOT NULL,
                              Y             DECIMAL(7,4) NOT NULL,
                              Z             DECIMAL(7,4) NOT NULL,
                              PRIMARY KEY (ATOM_ID),
                              FOREIGN KEY (ELEMENT_CODE) REFERENCES Elements);""")
        
        self.conn.execute("""CREATE TABLE IF NOT EXISTS Bonds
                             (BOND_ID       INTEGER NOT NULL,
                              A1            INTEGER NOT NULL,
                              A2            INTEGER NOT NULL,
                              EPAIRS        INTEGER NOT NULL,
                              PRIMARY KEY (BOND_ID) );""")
        
        self.conn.execute("""CREATE TABLE IF NOT EXISTS Molecules
                             (MOLECULE_ID   INTEGER NOT NULL,
                              NAME          TEXT NOT NULL UNIQUE,
                              PRIMARY KEY (MOLECULE_ID) );""")
        
        self.conn.execute("""CREATE TABLE IF NOT EXISTS MoleculeAtom
                             (MOLECULE_ID   INTEGER NOT NULL,
                              ATOM_ID       INTEGER NOT NULL,
                              PRIMARY KEY (MOLECULE_ID, ATOM_ID),
                              FOREIGN KEY (MOLECULE_ID) REFERENCES Molecules
                              FOREIGN KEY (ATOM_ID) REFERENCES Atoms);""")

        self.conn.execute("""CREATE TABLE IF NOT EXISTS MoleculeBond
                             (MOLECULE_ID   INTEGER NOT NULL,
                              BOND_ID       INTEGER NOT NULL,
                              PRIMARY KEY (MOLECULE_ID, BOND_ID),
                              FOREIGN KEY (MOLECULE_ID) REFERENCES Molecules
                              FOREIGN KEY (BOND_ID) REFERENCES Bonds);""")
        
    def __setitem__(self, table, values):
        self.conn.execute("""INSERT
                             INTO   %s %s
                             VALUES    %s;""" % (table, table_col[table], values))
        
    def rem_element(self, code):
        self.conn.execute("""DELETE
                             FROM   Elements
                             WHERE  ELEMENT_CODE = '%s';""" % (code))
    

    def add_atom(self, molname, atom):
        mol_id = self.conn.execute("""SELECT MOLECULE_ID
                                      FROM Molecules
                                      WHERE NAME = '%s';""" % (molname)).fetchall()
        values = (self.atom_id, atom.element, atom.x, atom.y, atom.z)
        ids = (mol_id[0][0], self.atom_id)
        
        self.conn.execute("""INSERT
                             INTO   Atoms (ATOM_ID, ELEMENT_CODE, X, Y, Z)
                             VALUES    %s;""" % (values.__str__()))
        
        self.conn.execute("""INSERT
                             INTO   MoleculeAtom (MOLECULE_ID, ATOM_ID)
                             VALUES    %s;""" % (ids.__str__()))
        
        self.atom_id += 1
        
    def add_bond(self, molname, bond):
        mol_id = self.conn.execute("""SELECT MOLECULE_ID
                                      FROM Molecules
                                      WHERE NAME = '%s';""" % (molname)).fetchall()
        values = (self.bond_id, bond.a1, bond.a2, bond.epairs)
        ids = (mol_id[0][0], self.bond_id)
        
        self.conn.execute("""INSERT
                             INTO   Bonds (BOND_ID, A1, A2, EPAIRS)
                             VALUES    %s;""" % (values.__str__()))
        
        self.conn.execute("""INSERT
                             INTO   MoleculeBond (MOLECULE_ID, BOND_ID)
                             VALUES    %s;""" % (ids.__str__()))
        
        self.bond_id += 1
        
    def add_molecule(self, name, fp):
        molecule = MolDisplay.Molecule()
        molecule.parse(fp)
        
        tup = (self.molecule_id, name)
        
        self.conn.execute("""INSERT
                             INTO   Molecules (MOLECULE_ID, NAME)
                             VALUES    %s;""" % (tup.__str__()))
        
        for i in range(molecule.atom_no):
            self.add_atom(name, molecule.get_atom(i))
            
        for i in range(molecule.bond_no):
            self.add_bond(name, molecule.get_bond(i))
            
        self.molecule_id += 1
        
    def load_mol(self, name):
        
        mol = MolDisplay.Molecule()
        
        atom_table = self.conn.execute("""SELECT *
                                          FROM Molecules, MoleculeAtom, Atoms
                                          WHERE (MoleculeAtom.MOLECULE_ID = Molecules.MOLECULE_ID
                                          AND MoleculeAtom.ATOM_ID = Atoms.ATOM_ID
                                          AND Molecules.NAME = '%s')
                                          ORDER BY ATOM_ID;""" % (name)).fetchall()
        
        for i in range(len(atom_table)):
            mol.append_atom(atom_table[i][5], atom_table[i][6], atom_table[i][7], atom_table[i][8])
            #print(atom_table[i][5], atom_table[i][6], atom_table[i][7], atom_table[i][8])
            
        bond_table = self.conn.execute("""SELECT *
                                          FROM Molecules, MoleculeBond, Bonds
                                          WHERE (MoleculeBond.MOLECULE_ID = Molecules.MOLECULE_ID
                                          AND MoleculeBond.BOND_ID = Bonds.BOND_ID
                                          AND Molecules.NAME = '%s')
                                          ORDER BY BOND_ID;""" % (name)).fetchall()
        
        for i in range(len(bond_table)):
            mol.append_bond(bond_table[i][5], bond_table[i][6], bond_table[i][7])
            #print(bond_table[i][5], bond_table[i][6], bond_table[i][7])
            
        return mol
    
    def get_mol(self):
        radius_table = self.conn.execute("""SELECT MOLECULE_ID, NAME
                                            FROM Molecules;""").fetchall()
        
        rad_dict = {}
        
        for i in range(len(radius_table)):
            rad_dict.update({radius_table[i][0]: radius_table[i][1]})
        
        #print(rad_dict)
        return rad_dict
            
    def radius(self):
        radius_table = self.conn.execute("""SELECT ELEMENT_CODE, RADIUS
                                            FROM Elements;""").fetchall()
        
        rad_dict = {}
        
        for i in range(len(radius_table)):
            rad_dict.update({radius_table[i][0]: radius_table[i][1]})
        
        #print(rad_dict)
        return rad_dict
    
    def element_name(self):
        name_table = self.conn.execute("""SELECT ELEMENT_CODE, ELEMENT_NAME
                                          FROM Elements;""").fetchall()
        
        name_dict = {}
        
        for i in range(len(name_table)):
            name_dict.update({name_table[i][0]: name_table[i][1]})
        
        #print(name_dict)
        return name_dict
    
    def radial_gradients(self):
        radial_table = self.conn.execute("""SELECT ELEMENT_NAME, COLOUR1, COLOUR2, COLOUR3
                                            FROM Elements;""").fetchall()
        
        #print(radial_table)
        
        radialGradientSVG = ""
        
        for i in range(len(radial_table)):
            radialGradientSVG += """\n <radialGradient id="%s" cx="-50%%" cy="-50%%" r="220%%" fx="20%%" fy="20%%">\n  <stop offset="0%%" stop-color="#%s"/>\n  <stop offset="50%%" stop-color="#%s"/>
  <stop offset="100%%" stop-color="#%s"/>\n </radialGradient>""" % (radial_table[i][0], radial_table[i][1], radial_table[i][2], radial_table[i][3])
            #print(radial_table[i][0], radial_table[i][1], radial_table[i][2], radial_table[i][3])

        return radialGradientSVG
        
if __name__ == "__main__":
    db = Database(reset=True)
    db.create_tables()
    
    db['Elements'] = ( 1, 'H', 'Hydrogen', 'FFFFFF', '050505', '020202', 25 )
    db['Elements'] = ( 6, 'C', 'Carbon', '808080', '010101', '000000', 40 )
    db['Elements'] = ( 7, 'N', 'Nitrogen', '0000FF', '000005', '000002', 40 )
    db['Elements'] = ( 8, 'O', 'Oxygen', 'FF0000', '050000', '020000', 40 )
    
    db.create_tables()
    
    fp = open( 'water3D-structure-CT1000292221.sdf' )
    db.add_molecule( 'Water', fp )
    
    fp = open( 'caffeine-3D-structure-CT1001987571.sdf' )
    db.add_molecule( 'Caffeine', fp )
    
    fp = open( 'CID_31260.sdf' )
    db.add_molecule( 'Isopentanol', fp )
    
    mol = db.load_mol('Water')
    
    MolDisplay.radius = db.radius();
    MolDisplay.element_name = db.element_name();
    MolDisplay.header += db.radial_gradients();
    
    for molecule in [ 'Water', 'Caffeine', 'Isopentanol' ]:
        mol = db.load_mol( molecule );
        mol.sort();
        fp = open( molecule + ".svg", "w" );
        fp.write( mol.svg() );
        fp.close(); 