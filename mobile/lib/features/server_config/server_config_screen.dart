import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/storage/app_state_provider.dart';
import '../../shared/widgets/app_scaffold.dart';
import '../../shared/widgets/brand_app_bar.dart';
import '../../shared/widgets/section_card.dart';
import '../../shared/widgets/status_banner.dart';
import '../../theme/app_colors.dart';

class ServerConfigScreen extends StatefulWidget {
  const ServerConfigScreen({super.key});

  @override
  State<ServerConfigScreen> createState() => _ServerConfigScreenState();
}

class _ServerConfigScreenState extends State<ServerConfigScreen> {
  final _formKey = GlobalKey<FormState>();
  late final TextEditingController _urlController;

  bool _testing = false;
  bool? _testOk; // null = not tested
  String? _errorText;

  @override
  void initState() {
    super.initState();
    final baseUrl = context.read<AppStateProvider>().baseUrl;
    _urlController = TextEditingController(text: baseUrl);
  }

  @override
  void dispose() {
    _urlController.dispose();
    super.dispose();
  }

  String? _validateUrl(String? v) {
    final s = (v ?? '').trim();
    if (s.isEmpty) return 'Required';
    final uri = Uri.tryParse(s);
    if (uri == null || !uri.hasScheme || uri.host.isEmpty) {
      return 'Invalid URL';
    }
    return null;
  }

  Future<void> _onTest() async {
    if (!_formKey.currentState!.validate()) return;

    final url = _urlController.text.trim();

    setState(() {
      _testing = true;
      _testOk = null;
      _errorText = null;
    });

    final ok = await context.read<AppStateProvider>().testConnection(url);

    if (!mounted) return;
    setState(() {
      _testing = false;
      _testOk = ok;
      _errorText = ok
          ? null
          : 'Could not reach the server. Check URL and backend is running.';
    });

    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(ok ? 'Connection successful ✅' : 'Connection failed ❌'),
      ),
    );
  }

  Future<void> _onSave() async {
    if (!_formKey.currentState!.validate()) return;

    final url = _urlController.text.trim();

    await context.read<AppStateProvider>().saveBaseUrl(url);

    if (!mounted) return;

    ScaffoldMessenger.of(
      context,
    ).showSnackBar(const SnackBar(content: Text('Saved ✅')));

    Navigator.pop(context);
  }

  @override
  Widget build(BuildContext context) {
    final baseUrl = context.watch<AppStateProvider>().baseUrl;

    return AppScaffold(
      appBar: const BrandAppBar(
        title: 'Server Config',
        subtitle: 'Set backend base URL and test connectivity',
      ),
      body: Form(
        key: _formKey,
        child: Column(
          children: [
            SectionCard(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Current',
                    style: TextStyle(fontWeight: FontWeight.w900),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    baseUrl,
                    style: const TextStyle(
                      color: AppColors.text2,
                      fontSize: 12,
                    ),
                  ),
                  const SizedBox(height: 10),
                  const Text(
                    'Tip: Emulator uses 10.0.2.2 to reach your host machine.',
                    style: TextStyle(color: AppColors.text3, fontSize: 12),
                  ),
                ],
              ),
            ),

            const SizedBox(height: 12),

            if (_testOk == true) ...[
              const StatusBanner.success('Connection is OK. You can save now.'),
              const SizedBox(height: 12),
            ] else if (_testOk == false) ...[
              StatusBanner.error(_errorText ?? 'Connection failed.'),
              const SizedBox(height: 12),
            ] else if (_testing) ...[
              const StatusBanner.warning('Testing connection...'),
              const SizedBox(height: 12),
            ],

            SectionCard(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Backend Base URL',
                    style: TextStyle(fontWeight: FontWeight.w900),
                  ),
                  const SizedBox(height: 10),
                  TextFormField(
                    controller: _urlController,
                    autocorrect: false,
                    enableSuggestions: false,
                    keyboardType: TextInputType.url,
                    textInputAction: TextInputAction.done,
                    validator: _validateUrl,
                    decoration: const InputDecoration(
                      hintText: 'http://10.0.2.2:8000',
                      prefixIcon: Icon(Icons.link),
                    ),
                  ),
                ],
              ),
            ),

            const SizedBox(height: 12),

            Row(
              children: [
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: _testing ? null : _onTest,
                    icon: _testing
                        ? const SizedBox(
                            width: 16,
                            height: 16,
                            child: CircularProgressIndicator(strokeWidth: 2),
                          )
                        : const Icon(Icons.wifi_tethering),
                    label: Text(_testing ? 'Testing...' : 'Test'),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: ElevatedButton.icon(
                    onPressed: _testing ? null : _onSave,
                    icon: const Icon(Icons.save),
                    label: const Text('Save'),
                  ),
                ),
              ],
            ),

            const SizedBox(height: 10),

            SectionCard(
              child: Row(
                children: [
                  Container(
                    width: 10,
                    height: 10,
                    decoration: BoxDecoration(
                      color: _testOk == null
                          ? AppColors.text3
                          : (_testOk == true
                                ? AppColors.success
                                : AppColors.error),
                      shape: BoxShape.circle,
                    ),
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Text(
                      _testOk == null
                          ? 'Status: Not tested'
                          : (_testOk == true
                                ? 'Status: OK ✅'
                                : 'Status: Failed ❌'),
                      style: const TextStyle(
                        color: AppColors.text2,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  ),
                  if (_testOk == false)
                    TextButton(
                      onPressed: _testing ? null : _onTest,
                      child: const Text('Retry'),
                    ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
