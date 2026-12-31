function out = sumo_link(action, varargin)
%SUMO_LINK  Connects MATLAB or Octave to sumo_bridge.py.
%   MATLAB calls the Python module directly (pyenv). Octave uses two named pipes. Both run the same Python code.
persistent fi fo d oct bMod
if isempty(oct), oct = exist('OCTAVE_VERSION', 'builtin') > 0; end
here = fileparts(mfilename('fullpath'));
if ~oct
    if isempty(bMod)
        if count(py.sys.path, here) == 0, insert(py.sys.path, int32(0), here); end
        bMod = py.importlib.import_module('sumo_bridge');
    end
    switch action
        case 'start',  out = jsondecode(char(bMod.start(varargin{1})));
        case 'step'
            cc = int32(varargin{1}(:).');
            if isscalar(cc), out = sscanf(char(bMod.step(py.list({cc}))), '%f').';
            else,            out = sscanf(char(bMod.step(cc)), '%f').';
            end
        case 'finish', out = jsondecode(char(bMod.finish()));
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
