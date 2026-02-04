import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/network/api_service.dart';
import '../../core/storage/app_state_provider.dart';
import '../../shared/widgets/app_scaffold.dart';
import '../../shared/widgets/brand_app_bar.dart';
import '../../shared/widgets/section_card.dart';
import '../../shared/widgets/status_banner.dart';
import '../../theme/app_colors.dart';

class MetricsScreen extends StatefulWidget {
  const MetricsScreen({super.key});

  @override
  State<MetricsScreen> createState() => _MetricsScreenState();
}

class _MetricsScreenState extends State<MetricsScreen> {
  bool _loading = false;
  String? _text;
  String? _error;

  Future<void> _load() async {
    final appState = context.read<AppStateProvider>();

    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      final api = ApiService(appState.baseUrl);
      final t = await api.metrics();

      if (!mounted) return;
      setState(() => _text = t);
    } catch (e) {
      if (!mounted) return;
      setState(() => _error = e.toString());
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  Widget build(BuildContext context) {
    return AppScaffold(
      appBar: BrandAppBar(
        title: 'Metrics',
        subtitle: 'Raw Prometheus / backend output',
        actions: [
          IconButton(
            onPressed: _loading ? null : _load,
            icon: const Icon(Icons.refresh),
          ),
          const SizedBox(width: 8),
        ],
      ),
      body: Column(
        children: [
          if (_loading) const LinearProgressIndicator(),
          if (_error != null) ...[
            const SizedBox(height: 12),
            StatusBanner.error(_error!),
          ],
          const SizedBox(height: 12),
          Expanded(
            child: SectionCard(
              padding: const EdgeInsets.all(12),
              child: SingleChildScrollView(
                child: Text(
                  _text ?? 'No metrics yet.',
                  style: const TextStyle(
                    fontFamily: 'monospace',
                    color: AppColors.text2,
                    height: 1.35,
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
