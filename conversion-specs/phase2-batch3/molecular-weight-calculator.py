SPEC = {
 'slug': 'molecular-weight-calculator',
 'title': 'Molecular Weight Calculator',
 'desc': 'Work out the molecular weight of a compound from up to four elements and their atom counts, with this free molecular weight calculator.',
 'catname': 'Other Calculators',
 'catpage': 'other-calculators.html',
 'niche': 'Other Calculators',
 'blurb': 'Add up element weights to get a compound molecular weight.',
 'fields': [
   {'id': 'el1', 'label': 'Element 1', 'type': 'select', 'value': 'H', 'options': [['H', 'Hydrogen (H)'], ['C', 'Carbon (C)'], ['N', 'Nitrogen (N)'], ['O', 'Oxygen (O)'], ['Na', 'Sodium (Na)'], ['Cl', 'Chlorine (Cl)'], ['Ca', 'Calcium (Ca)'], ['Fe', 'Iron (Fe)'], ['K', 'Potassium (K)'], ['S', 'Sulfur (S)'], ['P', 'Phosphorus (P)'], ['Mg', 'Magnesium (Mg)']]},
   {'id': 'n1', 'label': 'Atoms of element 1', 'value': '2'},
   {'id': 'el2', 'label': 'Element 2', 'type': 'select', 'value': 'O', 'options': [['H', 'Hydrogen (H)'], ['C', 'Carbon (C)'], ['N', 'Nitrogen (N)'], ['O', 'Oxygen (O)'], ['Na', 'Sodium (Na)'], ['Cl', 'Chlorine (Cl)'], ['Ca', 'Calcium (Ca)'], ['Fe', 'Iron (Fe)'], ['K', 'Potassium (K)'], ['S', 'Sulfur (S)'], ['P', 'Phosphorus (P)'], ['Mg', 'Magnesium (Mg)']]},
   {'id': 'n2', 'label': 'Atoms of element 2', 'value': '1'},
   {'id': 'el3', 'label': 'Element 3', 'type': 'select', 'value': 'C', 'options': [['H', 'Hydrogen (H)'], ['C', 'Carbon (C)'], ['N', 'Nitrogen (N)'], ['O', 'Oxygen (O)'], ['Na', 'Sodium (Na)'], ['Cl', 'Chlorine (Cl)'], ['Ca', 'Calcium (Ca)'], ['Fe', 'Iron (Fe)'], ['K', 'Potassium (K)'], ['S', 'Sulfur (S)'], ['P', 'Phosphorus (P)'], ['Mg', 'Magnesium (Mg)']]},
   {'id': 'n3', 'label': 'Atoms of element 3', 'value': '0'},
   {'id': 'el4', 'label': 'Element 4', 'type': 'select', 'value': 'N', 'options': [['H', 'Hydrogen (H)'], ['C', 'Carbon (C)'], ['N', 'Nitrogen (N)'], ['O', 'Oxygen (O)'], ['Na', 'Sodium (Na)'], ['Cl', 'Chlorine (Cl)'], ['Ca', 'Calcium (Ca)'], ['Fe', 'Iron (Fe)'], ['K', 'Potassium (K)'], ['S', 'Sulfur (S)'], ['P', 'Phosphorus (P)'], ['Mg', 'Magnesium (Mg)']]},
   {'id': 'n4', 'label': 'Atoms of element 4', 'value': '0'},
 ],
 'js': r'''function calc(inp){
  var w = {'H': 1.008, 'C': 12.011, 'N': 14.007, 'O': 15.999, 'Na': 22.990, 'Cl': 35.45, 'Ca': 40.078, 'Fe': 55.845, 'K': 39.098, 'S': 32.06, 'P': 30.974, 'Mg': 24.305};
  var total = 0;
  for(var i = 1; i <= 4; i++){
    var el = inp['el' + i], n = +inp['n' + i];
    if(!(el in w)){ return [['Result', 'Pick a valid element for every row.']]; }
    if(!(n >= 0)){ return [['Result', 'Atom counts must be zero or more.']]; }
    total += w[el] * n;
  }
  if(total <= 0){ return [['Result', 'Enter at least one atom.']]; }
  return [['Molecular weight (g/mol)', num(total, 2)]];
}''',
 'how': '''<p>A molecule's weight is the sum of the weights of its atoms. Each element has a standard atomic weight — hydrogen 1.008, carbon 12.011, oxygen 15.999, and so on — and you multiply each element's weight by how many atoms of it appear in the formula, then add the results together. Water, H₂O, is two hydrogens plus one oxygen: 2 × 1.008 + 15.999, which is about 18.02 g/mol.</p>
<p>Pick up to four elements and enter the atom count for each. Rows you do not need should be left at zero atoms, so they add nothing to the total. The calculator uses the standard atomic weights for the twelve common elements it offers.</p>
<p>Molecular weight is what turns a weighed sample into moles: divide the mass in grams by the molecular weight in grams per mole. That is why it sits at the start of most chemistry calculations, from preparing a solution to working out a reaction yield.</p>
<p>Example: Water, with 2 hydrogen atoms and 1 oxygen atom, has a molecular weight of 18.02 g/mol (2 × 1.008 + 15.999).</p>''',
 'test': [
   {'inp': {'el1': 'H', 'n1': 2, 'el2': 'O', 'n2': 1, 'el3': 'C', 'n3': 0, 'el4': 'N', 'n4': 0},
    'expect': [['Molecular weight (g/mol)', '18.02']]},
   {'inp': {'el1': 'C', 'n1': 1, 'el2': 'O', 'n2': 2, 'el3': 'H', 'n3': 0, 'el4': 'N', 'n4': 0},
    'expect': [['Molecular weight (g/mol)', '44.01']]},
   {'inp': {'el1': 'Na', 'n1': 1, 'el2': 'Cl', 'n2': 1, 'el3': 'H', 'n3': 0, 'el4': 'N', 'n4': 0},
    'expect': [['Molecular weight (g/mol)', '58.44']]},
   {'inp': {'el1': 'Ca', 'n1': 1, 'el2': 'C', 'n2': 1, 'el3': 'O', 'n3': 3, 'el4': 'H', 'n4': 0},
    'expect': [['Molecular weight (g/mol)', '100.09']]},
 ],
}

CATKEY = 'ecommerce'
