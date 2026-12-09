base = fileparts(mfilename("fullpath"));
opts = detectImportOptions(fullfile(base,"bouts.csv"), "TextType", "string");
opts = setvartype(opts, {"athlete_id","position","target_code","sex"}, "string");
bouts = readtable(fullfile(base,"bouts.csv"), opts);
shots = readtable(fullfile(base,"shots.csv"), "TextType", "string");
athletes = readtable(fullfile(base,"athletes.csv"), "TextType", "string");
assert(height(bouts)==356 && height(shots)==1780);
assert(sum(bouts.misses)==315);
disp(bouts(1:5,:));
