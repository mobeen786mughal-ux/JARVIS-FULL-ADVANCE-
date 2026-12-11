import 'dart:async';
import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:web_socket_channel/web_socket_channel.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() => runApp(const JarvisRemoteApp());

class JarvisRemoteApp extends StatelessWidget {
  const JarvisRemoteApp({super.key});
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'JARVIS Remote',
      debugShowCheckedModeBanner: false,
      theme: ThemeData.dark().copyWith(
        scaffoldBackgroundColor: const Color(0xFF060A10),
        colorScheme: const ColorScheme.dark(
          primary: Colors.cyanAccent,
          secondary: Colors.cyan,
          surface: Color(0xFF0A1420),
        ),
      ),
      home: const ControlPanel(),
    );
  }
}

class ControlPanel extends StatefulWidget {
  const ControlPanel({super.key});
  @override
  State<ControlPanel> createState() => _ControlPanelState();
}

class _ControlPanelState extends State<ControlPanel> {
  WebSocketChannel? _channel;
  Timer? _reconnectTimer;
  int _reconnectAttempts = 0;

  final _cmdController = TextEditingController();
  final _emailList = <Map<String, dynamic>>[];
  
  bool _connected = false;
  String _status = 'Disconnected';
  String pcIp = '';
  String token = '';

  final _notificationsPlugin = FlutterLocalNotificationsPlugin();

  @override
  void initState() {
    super.initState();
    _initNotifications();
    _loadSettingsAndConnect();
  }

  Future<void> _initNotifications() async {
    const androidSettings = AndroidInitializationSettings('@mipmap/ic_launcher');
    await _notificationsPlugin.initialize(
      const InitializationSettings(android: androidSettings),
    );
  }

  Future<void> _loadSettingsAndConnect() async {
    final prefs = await SharedPreferences.getInstance();
    setState(() {
      pcIp = prefs.getString('pcIp') ?? '';
      token = prefs.getString('token') ?? '';
    });
    if (pcIp.isNotEmpty && token.isNotEmpty) {
      _connectWebSocket();
    } else {
      setState(() => _status = 'Please set IP & Token in Settings');
      _showSettingsDialog(isFirstRun: true);
    }
  }

  void _connectWebSocket() {
    if (pcIp.isEmpty || token.isEmpty) return;

    try {
      final uri = Uri.parse('ws://$pcIp:8765/ws?token_q=$token');
      _channel = WebSocketChannel.connect(uri);
      _channel!.stream.listen(
        (message) {
          _handleMessage(message);
          _reconnectAttempts = 0;
          if (!_connected) {
            setState(() {
              _connected = true;
              _status = 'Connected to PC ($pcIp)';
            });
          }
        },
        onDone: _scheduleReconnect,
        onError: (e) => _scheduleReconnect(),
      );
    } catch (e) {
      _scheduleReconnect();
    }
  }

  void _scheduleReconnect() {
    if (!mounted) return;
    setState(() {
      _connected = false;
      _status = 'Disconnected. Reconnecting...';
    });
    if (_reconnectTimer?.isActive ?? false) return;
    _reconnectTimer = Timer(const Duration(seconds: 3), () {
      if (mounted && pcIp.isNotEmpty) _connectWebSocket();
    });
  }

  void _handleMessage(dynamic message) {
    final data = jsonDecode(message);
    if (data['type'] == 'email_list') {
      setState(() {
        _emailList.clear();
        _emailList.addAll(List<Map<String, dynamic>>.from(data['emails']));
      });
    } else if (data['type'] == 'result') {
      _showSnack('Result: ${data['result']}');
    } else if (data['type'] == 'error') {
      _showSnack('Error: ${data['message']}', isError: true);
    }
  }

  void _sendCommand(String cmd) {
    if (_channel == null || !_connected) {
      _showSnack('Not connected to PC', isError: true);
      return;
    }
    _channel!.sink.add(jsonEncode({'type': 'command', 'cmd': cmd}));
  }

  void _requestEmails() {
    if (_channel == null || !_connected) {
      _showSnack('Not connected to PC', isError: true);
      return;
    }
    _channel!.sink.add(jsonEncode({'type': 'check_emails'}));
  }

  void _showSnack(String msg, {bool isError = false}) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(msg),
        backgroundColor: isError ? Colors.redAccent : Colors.cyan.shade800,
      ),
    );
  }

  void _showSettingsDialog({bool isFirstRun = false}) {
    final ipCtrl = TextEditingController(text: pcIp);
    final tokenCtrl = TextEditingController(text: token);

    showDialog(
      context: context,
      barrierDismissible: !isFirstRun,
      builder: (context) {
        return AlertDialog(
          backgroundColor: const Color(0xFF0A1420),
          title: const Text('JARVIS Settings', style: TextStyle(color: Colors.cyanAccent)),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextField(
                controller: ipCtrl,
                decoration: const InputDecoration(
                  labelText: 'PC IP Address (e.g. 192.168.1.5)',
                  labelStyle: TextStyle(color: Colors.cyan),
                  enabledBorder: UnderlineInputBorder(borderSide: BorderSide(color: Colors.cyan)),
                ),
                style: const TextStyle(color: Colors.white),
              ),
              const SizedBox(height: 12),
              TextField(
                controller: tokenCtrl,
                decoration: const InputDecoration(
                  labelText: 'Mobile Token',
                  labelStyle: TextStyle(color: Colors.cyan),
                  enabledBorder: UnderlineInputBorder(borderSide: BorderSide(color: Colors.cyan)),
                ),
                style: const TextStyle(color: Colors.white),
              ),
            ],
          ),
          actions: [
            if (!isFirstRun)
              TextButton(
                onPressed: () => Navigator.pop(context),
                child: const Text('CANCEL', style: TextStyle(color: Colors.grey)),
              ),
            ElevatedButton(
              onPressed: () async {
                final prefs = await SharedPreferences.getInstance();
                await prefs.setString('pcIp', ipCtrl.text.trim());
                await prefs.setString('token', tokenCtrl.text.trim());
                setState(() {
                  pcIp = ipCtrl.text.trim();
                  token = tokenCtrl.text.trim();
                });
                Navigator.pop(context);
                _connectWebSocket();
              },
              style: ElevatedButton.styleFrom(backgroundColor: Colors.cyan.shade800),
              child: const Text('SAVE & CONNECT'),
            ),
          ],
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('J.A.R.V.I.S.', style: TextStyle(letterSpacing: 2, fontWeight: FontWeight.bold)),
        backgroundColor: Colors.black,
        foregroundColor: Colors.cyanAccent,
        actions: [
          Icon(_connected ? Icons.wifi : Icons.wifi_off, color: _connected ? Colors.greenAccent : Colors.redAccent),
          IconButton(
            icon: const Icon(Icons.settings, color: Colors.cyanAccent),
            onPressed: () => _showSettingsDialog(),
          ),
        ],
      ),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Status Bar
            Container(
              padding: const EdgeInsets.symmetric(vertical: 10, horizontal: 16),
              decoration: BoxDecoration(
                color: _connected ? Colors.green.withOpacity(0.1) : Colors.red.withOpacity(0.1),
                border: Border.all(color: _connected ? Colors.greenAccent : Colors.redAccent),
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(
                _status,
                style: TextStyle(color: _connected ? Colors.greenAccent : Colors.redAccent, fontWeight: FontWeight.bold),
                textAlign: TextAlign.center,
              ),
            ),
            const SizedBox(height: 20),

            // Command Input
            TextField(
              controller: _cmdController,
              decoration: InputDecoration(
                hintText: 'Type command (e.g. open notepad)',
                hintStyle: const TextStyle(color: Colors.grey),
                filled: true,
                fillColor: const Color(0xFF0A1420),
                enabledBorder: OutlineInputBorder(borderSide: const BorderSide(color: Colors.cyan), borderRadius: BorderRadius.circular(8)),
                focusedBorder: OutlineInputBorder(borderSide: const BorderSide(color: Colors.cyanAccent, width: 2), borderRadius: BorderRadius.circular(8)),
                prefixIcon: const Icon(Icons.terminal, color: Colors.cyan),
              ),
              style: const TextStyle(color: Colors.white),
              onSubmitted: (val) {
                if (val.trim().isNotEmpty) {
                  _sendCommand(val.trim());
                  _cmdController.clear();
                }
              },
            ),
            const SizedBox(height: 16),

            // Action Buttons
            Row(
              children: [
                Expanded(
                  child: ElevatedButton.icon(
                    onPressed: () {
                      final cmd = _cmdController.text.trim();
                      if (cmd.isNotEmpty) {
                        _sendCommand(cmd);
                        _cmdController.clear();
                      }
                    },
                    icon: const Icon(Icons.send),
                    label: const Text('SEND'),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.cyan.shade900,
                      foregroundColor: Colors.white,
                      padding: const EdgeInsets.symmetric(vertical: 14),
                    ),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: ElevatedButton.icon(
                    onPressed: _requestEmails,
                    icon: const Icon(Icons.email),
                    label: const Text('EMAILS'),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.cyan.shade900,
                      foregroundColor: Colors.white,
                      padding: const EdgeInsets.symmetric(vertical: 14),
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 24),

            // Email List Header
            const Text(
              'UNREAD EMAILS',
              style: TextStyle(color: Colors.cyanAccent, fontSize: 14, fontWeight: FontWeight.bold, letterSpacing: 1.5),
            ),
            const SizedBox(height: 8),

            // Email List
            Expanded(
              child: _emailList.isEmpty
                  ? const Center(child: Text('No emails loaded.\nTap EMAILS to fetch.', style: TextStyle(color: Colors.grey), textAlign: TextAlign.center))
                  : ListView.builder(
                      itemCount: _emailList.length,
                      itemBuilder: (context, i) {
                        final e = _emailList[i];
                        final subject = e['subject'] ?? '';
                        final isUrgent = _isUrgent(subject);
                        return Card(
                          color: isUrgent ? Colors.red.shade900.withOpacity(0.3) : const Color(0xFF0A1420),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(8),
                            side: BorderSide(color: isUrgent ? Colors.redAccent : Colors.cyan.withOpacity(0.3)),
                          ),
                          margin: const EdgeInsets.symmetric(vertical: 6),
                          child: ListTile(
                            leading: Icon(isUrgent ? Icons.warning_amber_rounded : Icons.email_outlined, color: isUrgent ? Colors.redAccent : Colors.cyan),
                            title: Text(subject, style: const TextStyle(color: Colors.white, fontWeight: FontWeight.bold)),
                            subtitle: Text('From: ${e['from'] ?? ''}\n${e['snippet'] ?? ''}', style: const TextStyle(color: Colors.grey), maxLines: 3, overflow: TextOverflow.ellipsis),
                          ),
                        );
                      },
                    ),
            ),
          ],
        ),
      ),
    );
  }

  bool _isUrgent(String subject) {
    final s = subject.toLowerCase();
    const kws = ['urgent', 'asap', 'immediately', 'critical', 'important'];
    return kws.any((k) => s.contains(k));
  }

  @override
  void dispose() {
    _reconnectTimer?.cancel();
    _channel?.sink.close();
    _cmdController.dispose();
    super.dispose();
  }
}
