CC = clang
CFLAGS = -Wall -std=c99 -pedantic
PYHPATH = /usr/include/python3.7
PYPATH = usr/lib/python3.7/config-3.7m-x86_64-linux-gnu
MOLPATH = /home/undergrad/2/bcutchal/CIS2750/A4

all: libmol.so _molecule.so

clean:
	rm -f *.o *.so molecule_wrap.c molecule.py

molecule_wrap.c: molecule.i
	swig -python molecule.i

molecule.py: molecule.i
	swig -python molecule.i

libmol.so: mol.o
	$(CC) mol.o -shared -lm -o libmol.so

mol.o: mol.c mol.h
	$(CC) $(CFLAGS) -c mol.c -fPIC -o mol.o

molecule_wrap.o: molecule_wrap.c
	$(CC) $(CFLAGS) -c molecule_wrap.c -fPIC -I $(PYHPATH) -o molecule_wrap.o

_molecule.so: molecule_wrap.o libmol.so
	$(CC) molecule_wrap.o -shared -l python3.7m -l mol -dynamiclib -L $(MOLPATH) -L $(PYPATH) -o _molecule.so

molpath:
	export LD_LIBRARY_PATH=$(MOLPATH)
