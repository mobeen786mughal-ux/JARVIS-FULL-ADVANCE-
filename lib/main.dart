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
      theme: ThemeData.dark().copyWith(
        primaryColor: Colors.cyan,
        scaffoldBackgroundColor: const Color(0xFF060A10),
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
  static const int _maxReconnectAttempts = 5;

  final _cmdController = TextEditingController();
  final _emailList = <Map<String, dynamic>>[];
  bool _connected = false;
  String _status = 'Disconnected';

  final _notificationsPlugin = FlutterLocalNotificationsPlugin();

  // ── CHANGE THESE ──────────────────────────────────────────
  final String pcIp = '192.168.1.100'; // Apne PC ka IP daalein
  final String token = 'YOUR_MOBILE_TOKEN'; // jarvis_mobile_token.txt se
  // ──────────────────────────────────────────────────────────

  @override
  void initState() {
    super.initState();
    _initNotifications();
    _connectWebSocket();
  }

  void _initNotifications() async {
    const androidSettings = AndroidInitializationSettings('@mipmap/ic_launcher');
    await _notificationsPlugin.initialize(
      const InitializationSettings(android: androidSettings),
    );
  }

  void _connectWebSocket() {
    if (_reconnectAttempts >= _maxReconnectAttempts) {
      setState(() => _status = 'Max reconnects reached. Tap to retry.');
      return;
    }
    try {
      final uri = Uri.parse('ws://$pcIp:8765/ws?token_q=$token');
      _channel = WebSocketChannel.connect(uri);
      _channel!.stream.listen(
        (message) {
          _handleMessage(message);
          _reconnectAttempts = 0;
          setState(() {
            _connected = true;
            _status = 'Connected to PC';
          });
        },
        onDone: _scheduleReconnect,
        onError: (e) {
          _scheduleReconnect();
        },
      );
    } catch (e) {
      _scheduleReconnect();
    }
  }

  void _scheduleReconnect() {
    setState(() {
      _connected = false;
      _status = 'Disconnected. Reconnecting...';
    });
    if (_reconnectTimer?.isActive ?? false) return;
    _reconnectTimer = Timer(const Duration(seconds: 3), () {
      if (!mounted) return;
      _reconnectAttempts++;
      _connectWebSocket();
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
      _showSnack('Command result: ${data['result']}');
    } else if (data['type'] == 'error') {
      _showSnack('Error: ${data['message']}', isError: true);
    } else if (data['type'] == 'urgent_call') {
      _showUrgentCallNotification(data);
    }
  }

  Future<void> _showUrgentCallNotification(Map<String, dynamic> data) async {
    const androidDetails = AndroidNotificationDetails(
      'urgent_call_channel',
      'Urgent Calls',
      channelDescription: 'Notifications for urgent emails',
      importance: Importance.max,
      priority: Priority.high,
      fullScreenIntent: true,
      playSound: true,
    );
    await _notificationsPlugin.show(
      0,
      '🚨 URGENT JARVIS ALERT',
      'Urgent email: ${data['subject'] ?? 'Check PC'}',
      const NotificationDetails(android: androidDetails),
      payload: jsonEncode(data),
    );
  }

  void _sendCommand(String cmd) {
    if (_channel == null || !_connected) {
      _showSnack('Not connected to PC', isError: true);
      return;
    }
    final payload = jsonEncode({'type': 'command', 'cmd': cmd});
    _channel!.sink.add(payload);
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
        backgroundColor: isError ? Colors.redAccent : Colors.cyan.shade700,
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('JARVIS Remote'),
        backgroundColor: Colors.black,
        foregroundColor: Colors.cyan,
        actions: [
          Icon(
            _connected ? Icons.wifi : Icons.wifi_off,
            color: _connected ? Colors.green : Colors.red,
          ),
          const SizedBox(width: 12),
        ],
      ),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // Status bar
            Container(
              padding: const EdgeInsets.all(8),
              decoration: BoxDecoration(
                color: Colors.cyan.withOpacity(0.1),
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(
                _status,
                style: const TextStyle(color: Colors.cyan, fontSize: 14),
                textAlign: TextAlign.center,
              ),
            ),
            const SizedBox(height: 16),

            // Command input
            TextField(
              controller: _cmdController,
              decoration: InputDecoration(
                labelText: 'Command (e.g. open notepad)',
                labelStyle: const TextStyle(color: Colors.cyan),
                enabledBorder: const OutlineInputBorder(
                  borderSide: BorderSide(color: Colors.cyan),
                ),
                focusedBorder: const OutlineInputBorder(
                  borderSide: BorderSide(color: Colors.cyan, width: 2),
                ),
              ),
              style: const TextStyle(color: Colors.white),
              onSubmitted: (val) {
                if (val.trim().isNotEmpty) {
                  _sendCommand(val.trim());
                  _cmdController.clear();
                }
              },
            ),
            const SizedBox(height: 12),

            // Buttons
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
                      backgroundColor: Colors.cyan.shade800,
                      foregroundColor: Colors.white,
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
                      backgroundColor: Colors.cyan.shade800,
                      foregroundColor: Colors.white,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),

            // Email list
            const Text(
              'Unread Emails',
              style: TextStyle(
                color: Colors.cyan,
                fontSize: 16,
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 8),
            Expanded(
              child: _emailList.isEmpty
                  ? const Center(
                      child: Text(
                        'No emails loaded.\nTap EMAILS to fetch.',
                        style: TextStyle(color: Colors.grey),
                        textAlign: TextAlign.center,
                      ),
                    )
                  : ListView.builder(
                      itemCount: _emailList.length,
                      itemBuilder: (context, i) {
                        final e = _emailList[i];
                        final subject = e['subject'] ?? '';
                        final isUrgent = _isUrgent(subject);
                        return Card(
                          color: isUrgent
                              ? Colors.red.shade900.withOpacity(0.4)
                              : Colors.cyan.shade900.withOpacity(0.2),
                          margin: const EdgeInsets.symmetric(vertical: 4),
                          child: ListTile(
                            leading: Icon(
                              isUrgent ? Icons.warning : Icons.email,
                              color: isUrgent ? Colors.redAccent : Colors.cyan,
                            ),
                            title: Text(
                              subject,
                              style: const TextStyle(
                                color: Colors.white,
                                fontWeight: FontWeight.w600,
                              ),
                            ),
                            subtitle: Text(
                              'From: ${e['from'] ?? ''}\n${e['snippet'] ?? ''}',
                              style: const TextStyle(color: Colors.grey),
                              maxLines: 3,
                              overflow: TextOverflow.ellipsis,
                            ),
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
