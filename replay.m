% Regenerate the x coordinates (electricity consumption) of the markers in Fig. 3 of Zhou et al.,
% "Optimal operation of energy-intensive load considering electricity carbon market", Heliyon 2024
% (PMC11320300). Runs in MATLAB and in GNU Octave.
%
% MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded with
% 5489. Octave has no rng('default'), so the same Mersenne Twister state is loaded from
% mt19937_seed5489_state.txt (624 state words plus the position word, as Octave expects); the first
% two draws are then 0.8147 and 0.9058, MATLAB's well-known first values.
%
% fig3_markers.csv holds the marker positions read from the vector figure, in data units. PDF
% coordinates scatter by about 1.5 MWh on this axis, so "reproduced" means within 2 MWh.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
u = rand(2215, 1);
skipped = [2116 2119 2126 2135 2136 2143 2148 2152 2154 2157 2159 2168 2175 2183 ...
           2191 2192 2195 2198 2202 2204 2213];     % draws (0-based) that no marker shows
kept = setdiff(2115:2214, skipped);                 % 79 draws, markers 1-79 in order
generated = 500 + 87000 * u(kept + 1);              % u(k + 1) is the draw at 0-based position k

fid = fopen('fig3_markers.csv'); fgetl(fid); published = [];
while true
  l = fgetl(fid); if ~ischar(l), break; end
  f = strsplit(l, ',', 'CollapseDelimiters', false); published(end+1, 1) = str2double(f{2});
end
fclose(fid);

d = abs(published(1:79) - generated(:));
tol = 2.0;
fprintf('first draws: %.4f %.4f\n', u(1), u(2));
fprintf('max |published - generated| = %.2f MWh (tolerance %.1f MWh)\n', max(d), tol);
fprintf('%d of 79 claimed markers reproduced within %.1f MWh (%d data markers in the figure; marker 80 not identified).\n', nnz(d <= tol), tol, numel(published));
