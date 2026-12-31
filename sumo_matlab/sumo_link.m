function out = sumo_link(action, varargin)
%SUMO_LINK  Connects MATLAB or Octave to sumo_bridge.py.
%   MATLAB calls the Python module directly (pyenv). Octave uses two named pipes. Both run the same Python code.
persistent fi fo d oct
if isempty(oct), oct = exist('OCTAVE_VERSION', 'builtin') > 0; end
here = fileparts(mfilename('fullpath'));
if ~oct
    if count(py.sys.path, here) == 0, insert(py.sys.path, int32(0), here); end
    b = py.importlib.import_module('sumo_bridge');
    switch action
        case 'start',  out = jsondecode(char(b.start(varargin{1})));
        case 'step',   out = sscanf(char(b.step(int32(varargin{1}(:).'))), '%f').';
        case 'finish', out = jsondecode(char(b.finish()));
    end
    return
end
switch action
    case 'start'
        d = tempname(); mkdir(d); system(sprintf('mkfifo %s/i %s/o', d, d));
        system(sprintf('python3 %s/sumo_bridge.py %s/i %s/o 2> %s/err &', here, d, d, d));
        fi = fopen([d '/i'], 'w'); fo = fopen([d '/o'], 'r');
        fprintf(fi, 'start %s\n', varargin{1}); fflush(fi); s = fgetl(fo);
        if ~ischar(s), error('sumo_link: %s', fileread([d '/err'])); end
        out = jsondecode(s);
    case 'step'
        fprintf(fi, 'step%s\n', sprintf(' %d', varargin{1})); fflush(fi); s = fgetl(fo);
        if ~ischar(s), error('sumo_link: %s', fileread([d '/err'])); end
        out = sscanf(s, '%f').';
    case 'finish'
        fprintf(fi, 'finish\n'); fflush(fi); out = jsondecode(fgetl(fo)); fclose(fi); fclose(fo);
        delete([d '/i']); delete([d '/o']); delete([d '/err']); rmdir(d);
end
end
