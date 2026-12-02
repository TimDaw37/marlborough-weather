# Modern accepted names. Default: GBIF Backbone Taxonomy species-match API (queried 2 Dec 2026, gbif_match.json).
# Overrides: where GBIF's match is to genus only, or where the 1873 British usage differs from the
# strict type of the name, the name follows Stace (2019) New Flora of the British Isles, 4th ed., as interpreted here.
OVERRIDE = {
 3: ('Ficaria verna', 'Stace 2019', 'GBIF accepts Ranunculus ficaria; Stace 2019 uses Ficaria verna'),
 17: ('Helianthemum nummularium', 'Stace 2019 (interpretation)', 'H. vulgare of 19th-c. British floras = Common Rock-rose'),
 20: ('Silene vulgaris', 'GBIF + Stace 2019', ''),
 21: ('Silene latifolia', 'Stace 2019 (interpretation)', 'Lychnis vespertina = White Campion; GBIF matched genus only'),
 23: ('Stellaria holostea', 'Stace 2019', 'GBIF accepts Rabelera holostea'),
 40: ('Onobrychis viciifolia', 'Stace 2019 (interpretation)', 'Sainfoin; GBIF matched genus only'),
 42: ('Filipendula ulmaria', 'GBIF + Stace 2019', ''),
 44: ('Potentilla anserina', 'Stace 2019', 'GBIF accepts Argentina anserina'),
 50: ('Crataegus monogyna (probable)', 'Stace 2019 (interpretation)', 'C. oxyacantha of 19th-c. British floras covered both hawthorns; C. monogyna is the common one; GBIF matched genus only'),
 55: ('Conopodium majus', 'Stace 2019 (interpretation)', 'Bunium flexuosum = Pignut; GBIF matched genus only'),
 63: ('Cruciata laevipes', 'Stace 2019', 'GBIF accepts Galium cruciatum'),
 67: ('Petasites hybridus', 'Stace 2019 (interpretation)', 'Butterbur; GBIF matched genus only'),
 70: ('Leucanthemum vulgare', 'GBIF + Stace 2019', ''),
 72: ('Cirsium palustre', 'Stace 2019 (interpretation)', 'Marsh Thistle; GBIF returned Carduus palustris as accepted'),
 74: ('Leontodon hispidus', 'Stace 2019 (interpretation)', 'Rough Hawkbit; GBIF matched genus only'),
 81: ('Buglossoides arvensis', 'Stace 2019 (interpretation)', 'Corn Gromwell; GBIF matched family only'),
 85: ('Rhinanthus minor', 'Stace 2019 (interpretation)', 'R. crista-galli of British floras = Yellow-rattle; GBIF matched genus only'),
 88: ('Thymus drucei (probable)', 'Stace 2019 (interpretation)', 'T. serpyllum of older British floras was an aggregate; on chalk downs the plant is T. drucei'),
 103: ('Anacamptis morio', 'Stace 2019', 'GBIF accepts Orchis morio'),
 105: ('Dactylorhiza fuchsii (probable)', 'Stace 2019 (interpretation)', 'Orchis maculata of 19th-c. floras included D. fuchsii and D. maculata; on chalk most likely D. fuchsii'),
 106: ('Platanthera chlorantha', 'Stace 2019 (interpretation)', 'Greater Butterfly-orchid; GBIF matched family only'),
 114: ('Carex caryophyllea', 'Stace 2019 (interpretation)', '"C. praecox" of 19th-c. British floras = Spring-sedge; C. praecox Schreb. is a different continental species'),
 115: ('Carex flacca', 'Stace 2019 (interpretation)', 'Glaucous Sedge; GBIF matched genus only'),
 124: ('Equisetum arvense', 'GBIF', 'a horsetail: Preston\'s "first flower" is the first fertile (cone-bearing) shoot'),
}
