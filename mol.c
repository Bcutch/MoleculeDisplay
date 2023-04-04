#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "mol.h"

# define M_PI		3.14159265358979323846	/* pi */

void atomset(atom *atom, char element[3], double *x, double *y, double *z) {
  strcpy(atom->element, element);
  atom->x = *x;
  atom->y = *y;
  atom->z = *z;
}

void atomget(atom *atom, char element[3], double *x, double *y, double *z) {
  strcpy(element, atom->element);
  *x = atom->x;
  *y = atom->y;
  *z = atom->z;
}

void bondset( bond *bond, unsigned short *a1, unsigned short *a2, atom
**atoms, unsigned char *epairs ) {
  bond->epairs = *epairs;
  bond->a1 = *a1;
  bond->a2 = *a2;
  bond->atoms = *(atoms);
  compute_coords(bond);
}

void bondget( bond *bond, unsigned short *a1, unsigned short *a2, atom
**atoms, unsigned char *epairs ) {
  *epairs = bond->epairs;
  *a1 = bond->a1;
  *a2 = bond->a2;
  *(atoms) = bond->atoms;
}

molecule *molmalloc(unsigned short atom_max, unsigned short bond_max) {
  molecule *mol = malloc(sizeof(struct molecule));
  mol->atom_max = atom_max;
  mol->atom_no = 0;
  mol->atoms = malloc(sizeof(struct atom) * atom_max);
  mol->atom_ptrs = malloc(sizeof(struct atom *) * atom_max);
  mol->bond_max = bond_max;
  mol->bond_no = 0;
  mol->bonds = malloc(sizeof(struct bond) * bond_max);
  mol->bond_ptrs = malloc(sizeof(struct bond *) * bond_max);
  return mol;
}

molecule *molcopy(molecule *src) {
  molecule *mol = molmalloc(src->atom_max, src->bond_max);

  for (int i = 0; i < src->atom_no; i++) {
    molappend_atom(mol, &(src->atoms[i]));
  }

  for (int i = 0; i < src->bond_no; i++) {
    molappend_bond(mol, &(src->bonds[i]));
  }

  return mol;
}

void molfree(molecule *ptr) {
  free(ptr->bonds);
  free(ptr->bond_ptrs);
  free(ptr->atoms);
  free(ptr->atom_ptrs);
  free(ptr);
}

void molfix_atom_ptrs( molecule *molecule) {
    for (int i = 0; i < molecule->atom_no; i++){
        molecule->atom_ptrs[i] = &(molecule->atoms[i]);
    }
}

void molfix_bond_ptrs( molecule *molecule) {
    for (int i = 0; i < molecule->bond_no; i++){
        molecule->bond_ptrs[i] = &(molecule->bonds[i]);
    }
}

void molappend_atom( molecule *molecule, atom *atom ){
    if (molecule->atom_max == 0) {
        molecule->atom_max = 2;
        molecule->atoms = realloc(molecule->atoms, sizeof(struct atom) * molecule->atom_max);
        molecule->atom_ptrs = realloc(molecule->atom_ptrs, sizeof(struct atom *) * molecule->atom_max);
    }

    molecule->atoms[molecule->atom_no] = *atom;
    molecule->atom_ptrs[molecule->atom_no] = &(molecule->atoms[molecule->atom_no]);
    molecule->atom_no++;

    if (molecule->atom_no == molecule->atom_max) {
        molecule->atom_max = molecule->atom_max * 2;
        molecule->atoms = realloc(molecule->atoms, sizeof(struct atom) * molecule->atom_max);
        molecule->atom_ptrs = realloc(molecule->atom_ptrs, sizeof(struct atom *) * molecule->atom_max);
        molfix_atom_ptrs(molecule);
    }
}

void molappend_bond( molecule *molecule, bond *bond ){
    if (molecule->bond_max == 0) {
        molecule->bond_max = 2;
        molecule->bonds = realloc(molecule->bonds, sizeof(struct bond) * molecule->bond_max);
        molecule->bond_ptrs = realloc(molecule->bond_ptrs, sizeof(struct bond *) * molecule->bond_max);
    }

    molecule->bonds[molecule->bond_no] = *bond;
    molecule->bond_ptrs[molecule->bond_no] = &(molecule->bonds[molecule->bond_no]);
    molecule->bond_no++;

    if (molecule->bond_no == molecule->bond_max) {
        molecule->bond_max = molecule->bond_max * 2;
        molecule->bonds = realloc(molecule->bonds, sizeof(struct bond) * molecule->bond_max);
        molecule->bond_ptrs = realloc(molecule->bond_ptrs, sizeof(struct bond *) * molecule->bond_max);
        molfix_bond_ptrs(molecule);
    }
}

int atom_cmp(const void *a, const void *b) {
  struct atom *atom_a;
  struct atom *atom_b;

  atom_a = *(struct atom **)a;
  atom_b = *(struct atom **)b;

  if ((atom_a->z) > (atom_b->z)) {
    return 1;
  } else if ((atom_a->z) < (atom_b->z)) {
    return -1;
  } else {
    return 0;
  }

}

int bond_cmp(const void *a, const void *b) {

  struct bond *bond_a, *bond_b;

  bond_a = *(struct bond **)a;
  bond_b = *(struct bond **)b;

  if (bond_a->z > bond_b->z) {
    return 1;
  }

  if (bond_a->z < bond_b->z) {
    return -1;
  }

  return 0;
}

void molsort(molecule *molecule) {
  qsort(molecule->atom_ptrs, molecule->atom_no, sizeof(struct atom *), atom_cmp);
  qsort(molecule->bond_ptrs, molecule->bond_no, sizeof(struct bond *), bond_cmp);
}

void xrotation( xform_matrix xform_matrix, unsigned short deg ) {
  double rad = deg * (M_PI / 180.0);
  xform_matrix[0][0] = 1;
  xform_matrix[0][1] = 0;
  xform_matrix[0][2] = 0;
  xform_matrix[1][0] = 0;
  xform_matrix[1][1] = cos(rad);
  xform_matrix[1][2] = -sin(rad);
  xform_matrix[2][0] = 0;
  xform_matrix[2][1] = sin(rad);
  xform_matrix[2][2] = cos(rad);
}

void yrotation( xform_matrix xform_matrix, unsigned short deg ) {
  double rad = deg * (M_PI / 180.0);
  xform_matrix[0][0] = cos(rad);
  xform_matrix[0][1] = 0;
  xform_matrix[0][2] = sin(rad);
  xform_matrix[1][0] = 0;
  xform_matrix[1][1] = 1;
  xform_matrix[1][2] = 0;
  xform_matrix[2][0] = -sin(rad);
  xform_matrix[2][1] = 0;
  xform_matrix[2][2] = cos(rad);
}

void zrotation( xform_matrix xform_matrix, unsigned short deg ) {
  double rad = deg * (M_PI / 180.0);
  xform_matrix[0][0] = cos(rad);
  xform_matrix[0][1] = -sin(rad);
  xform_matrix[0][2] = 0;
  xform_matrix[1][0] = sin(rad);
  xform_matrix[1][1] = cos(rad);
  xform_matrix[1][2] = 0;
  xform_matrix[2][0] = 0;
  xform_matrix[2][1] = 0;
  xform_matrix[2][2] = 1;
}

void mol_xform( molecule *molecule, xform_matrix matrix ) {
  for (int i = 0; i < molecule->atom_no; i++) {
    double temp_x = (molecule->atoms[i]).x;
    double temp_y = (molecule->atoms[i]).y;
    double temp_z = (molecule->atoms[i]).z;

    (molecule->atoms[i]).x = (matrix[0][0] * temp_x) + (matrix[0][1] * temp_y) +
      (matrix[0][2] * temp_z);

    (molecule->atoms[i]).y = (matrix[1][0] * temp_x) + (matrix[1][1] * temp_y) +
      (matrix[1][2] * temp_z);

    (molecule->atoms[i]).z = (matrix[2][0] * temp_x) + (matrix[2][1] * temp_y) +
      (matrix[2][2] * temp_z);
  }
  for(int i = 0; i < molecule->bond_no; i++) {
    compute_coords(&molecule->bonds[i]);
  }
}

void compute_coords(bond *bond) {
  atom atom_a = (bond->atoms[bond->a1]);
  atom atom_b = (bond->atoms[bond->a2]);
  bond->z = ((atom_a).z + (atom_b).z) / 2;
  bond->x1 = (atom_a).x;
  bond->x2 = (atom_b).x;
  bond->y1 = (atom_a).y;
  bond->y2 = (atom_b).y;
  bond->dx = (atom_b).x - (atom_a).x;
  bond->dy = (atom_b).y - (atom_a).y;
  bond->len = sqrt(pow(bond->dx, 2) + pow(bond->dy, 2));
  bond->dx = bond->dx / bond->len;
  bond->dy = bond->dy / bond->len;
}
