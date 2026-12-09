base = fileparts(mfilename('fullpath'));
opts = detectImportOptions(fullfile(base, 'bouts.csv'), 'TextType', 'string');
opts = setvartype(opts, {'athlete_id','target_code'}, 'string');
bouts = readtable(fullfile(base, 'bouts.csv'), opts);
shots = readtable(fullfile(base, 'shots.csv'), 'TextType', 'string');
men = bouts(bouts.event == "Men", :);
women = bouts(bouts.event == "Women", :);
% Optional workbook import:
% opts = detectImportOptions(fullfile(base, 'Biathlon_2026_Shooting.xlsx'), 'Sheet', 'Bouts', 'TextType', 'string');
% opts = setvartype(opts, {'athlete_id','target_code'}, 'string');
% bouts = readtable(fullfile(base, 'Biathlon_2026_Shooting.xlsx'), opts);
assert(height(bouts) == 716 && height(shots) == 3580);
assert(all(bouts.hits + bouts.misses == 5));
assert(all(strlength(bouts.target_code) == 5));
