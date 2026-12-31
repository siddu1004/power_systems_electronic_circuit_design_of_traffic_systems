function out = sumo_tcp_link(mode, action, varargin)
%SUMO_TCP_LINK  Fast localhost TCP client to sumo_tcp_server.py (libsumo 1.29).
%   Zero console windows on Windows, zero pyenv 3.14 overhead (~2-5 s/run).
%   mode: 'claude' (for sumo_run.m) or 'fast' (binary float64) or 'ml' (JSON).
persistent sock br pw din pf
if strcmp(action, 'start')
    here = fileparts(mfilename('fullpath'));
    venvPy = 'C:\Users\saisi\.antigravity-ide\external\sumo_venv\Scripts\pythonw.exe';
    pf = [tempname '.port'];
    srvPy = fullfile(here, 'sumo_tcp_server.py');
    % Launch hidden via Java ProcessBuilder (zero cmd/console window flash!)
    pb = java.lang.ProcessBuilder({venvPy, srvPy, mode, pf});
    pb.redirectErrorStream(true);
    pb.start();
    % Wait briefly for port file
    t0 = tic;
    while ~exist(pf, 'file') || dir(pf).bytes == 0
        if toc(t0) > 15, error('sumo_tcp_link: server failed to start'); end
        pause(0.02);
    end
    port = str2double(strtrim(fileread(pf)));
    delete(pf);
    sock = java.net.Socket('127.0.0.1', port);
    sock.setTcpNoDelay(true);
    sock.setSoTimeout(600000);
    br = java.io.BufferedReader(java.io.InputStreamReader(sock.getInputStream(), 'UTF-8'));
    din = java.io.DataInputStream(sock.getInputStream());
    pw = java.io.PrintWriter(java.io.OutputStreamWriter(sock.getOutputStream(), 'UTF-8'), true);
    pw.println(['start ' varargin{1}]);
    out = jsondecode(char(br.readLine()));
elseif strcmp(action, 'step')
    if strcmp(mode, 'fast')
        pw.println(['step ' varargin{1}]);
        ln = br.readLine();
        if isempty(ln), error('sumo_tcp_link: EOF from server during step'); end
        raw = java.util.Base64.getDecoder().decode(ln);
        out = typecast(typecast(int8(raw), 'uint8'), 'double').';
    elseif strcmp(mode, 'claude')
        codes = varargin{1}(:).';
        pw.println(['step' sprintf(' %d', codes)]);
        ln = br.readLine();
        if isempty(ln), error('sumo_tcp_link: EOF from server during claude step'); end
        raw = java.util.Base64.getDecoder().decode(ln);
        out = typecast(typecast(int8(raw), 'uint8'), 'double').';
    else
        pw.println(['step ' varargin{1}]);
        out = jsondecode(char(br.readLine()));
    end
elseif strcmp(action, 'finish')
    pw.println('finish');
    if strcmp(mode, 'fast')
        ln = br.readLine();
        if isempty(ln), error('sumo_tcp_link: EOF from server during finish'); end
        raw = java.util.Base64.getDecoder().decode(ln);
        out = typecast(typecast(int8(raw), 'uint8'), 'double').';
    else
        out = jsondecode(char(br.readLine()));
    end
    try sock.close(); catch, end
    sock = []; br = []; pw = []; din = [];
end
end

function bytes = read_bytes(din, n)
bb = java.nio.ByteBuffer.allocate(n);
din.readFully(bb.array(), 0, n);
bytes = typecast(int8(bb.array()), 'uint8');
end
