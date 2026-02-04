import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/network/api_service.dart';
import '../../core/storage/app_state_provider.dart';
import '../../shared/widgets/app_scaffold.dart';
import '../../shared/widgets/brand_app_bar.dart';
import '../../shared/widgets/section_card.dart';
import '../../shared/widgets/status_banner.dart';
import '../../theme/app_colors.dart';

class AgentChatScreen extends StatefulWidget {
  const AgentChatScreen({super.key});

  @override
  State<AgentChatScreen> createState() => _AgentChatScreenState();
}

class _AgentChatScreenState extends State<AgentChatScreen> {
  final _controller = TextEditingController();
  bool _loading = false;
  String? _error;
  Map<String, dynamic>? _result;
  int _maxSteps = 6;

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  Future<void> _runAgent() async {
    final text = _controller.text.trim();
    if (text.isEmpty || _loading) return;

    final appState = context.read<AppStateProvider>();
    final storedFilename = appState.storedFilename;

    if (storedFilename.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Upload/select a document first.')),
      );
      return;
    }

    setState(() {
      _loading = true;
      _error = null;
      _result = null;
    });

    try {
      final api = ApiService(appState.baseUrl);
      final res = await api.agentChat(
        storedFilename: storedFilename,
        message: text,
        maxSteps: _maxSteps,
        dim: 1024,
        alpha: 0.6,
      );

      if (!mounted) return;
      setState(() => _result = res);
    } catch (e) {
      if (!mounted) return;
      setState(() => _error = e.toString());
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final storedFilename = context.watch<AppStateProvider>().storedFilename;

    final finalAnswer = _result?['final_answer']?.toString();
    final stepLogs = (_result?['step_logs'] is List)
        ? (_result!['step_logs'] as List)
        : const [];
    final evidence = (_result?['evidence'] is List)
        ? (_result!['evidence'] as List)
        : const [];

    return AppScaffold(
      appBar: BrandAppBar(
        title: 'Agent Chat',
        subtitle: storedFilename.isEmpty
            ? 'No document selected'
            : 'Doc: $storedFilename',
      ),
      body: Column(
        children: [
          SectionCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Message',
                  style: TextStyle(fontWeight: FontWeight.w800),
                ),
                const SizedBox(height: 10),
                TextField(
                  controller: _controller,
                  minLines: 1,
                  maxLines: 3,
                  decoration: const InputDecoration(
                    hintText: 'e.g., summarize this document',
                  ),
                ),
                const SizedBox(height: 12),
                Row(
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Max steps: $_maxSteps',
                            style: const TextStyle(color: AppColors.text2),
                          ),
                          Slider(
                            value: _maxSteps.toDouble(),
                            min: 1,
                            max: 12,
                            divisions: 11,
                            label: '$_maxSteps',
                            onChanged: _loading
                                ? null
                                : (v) => setState(() => _maxSteps = v.round()),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(width: 12),
                    ElevatedButton.icon(
                      onPressed: _loading ? null : _runAgent,
                      icon: _loading
                          ? const SizedBox(
                              width: 16,
                              height: 16,
                              child: CircularProgressIndicator(strokeWidth: 2),
                            )
                          : const Icon(Icons.smart_toy),
                      label: Text(_loading ? 'Running...' : 'Run Agent'),
                    ),
                  ],
                ),
              ],
            ),
          ),

          const SizedBox(height: 12),

          if (_error != null) ...[
            StatusBanner.error(_error!),
            const SizedBox(height: 12),
          ],
          if (_loading) const LinearProgressIndicator(),

          const SizedBox(height: 12),

          Expanded(
            child: ListView(
              children: [
                if (finalAnswer != null) ...[
                  const Text(
                    'Final Answer',
                    style: TextStyle(fontWeight: FontWeight.w900),
                  ),
                  const SizedBox(height: 8),
                  SectionCard(child: Text(finalAnswer)),
                  const SizedBox(height: 16),
                ],

                if (stepLogs.isNotEmpty) ...[
                  const Text(
                    'Step Logs',
                    style: TextStyle(fontWeight: FontWeight.w900),
                  ),
                  const SizedBox(height: 8),
                  ...stepLogs.map((e) => _stepLogTile(e)).toList(),
                  const SizedBox(height: 16),
                ],

                if (evidence.isNotEmpty) ...[
                  const Text(
                    'Evidence',
                    style: TextStyle(fontWeight: FontWeight.w900),
                  ),
                  const SizedBox(height: 8),
                  ...evidence.map((e) => _evidenceTile(e)).toList(),
                ],

                if (finalAnswer == null && !_loading && _error == null)
                  const Padding(
                    padding: EdgeInsets.only(top: 24),
                    child: Text(
                      'Send a message to run the agent.',
                      style: TextStyle(color: AppColors.text2),
                    ),
                  ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _stepLogTile(dynamic raw) {
    final m = raw is Map ? raw : {};
    final step = m['step']?.toString() ?? '-';
    final tool = m['tool_name']?.toString() ?? '';
    final thought = m['thought']?.toString() ?? '';
    final preview = m['tool_result_preview']?.toString() ?? '';

    return SectionCard(
      child: ListTile(
        contentPadding: EdgeInsets.zero,
        title: Text(
          'Step $step • $tool',
          style: const TextStyle(fontWeight: FontWeight.w800),
        ),
        subtitle: Text(thought.isEmpty ? '(no thought)' : thought),
        trailing: preview.isEmpty
            ? null
            : const Icon(Icons.open_in_new, color: AppColors.text2),
        onTap: preview.isEmpty
            ? null
            : () => showDialog(
                context: context,
                builder: (_) => AlertDialog(
                  title: Text('Tool result preview (Step $step)'),
                  content: SingleChildScrollView(child: Text(preview)),
                  actions: [
                    TextButton(
                      onPressed: () => Navigator.pop(context),
                      child: const Text('Close'),
                    ),
                  ],
                ),
              ),
      ),
    );
  }

  Widget _evidenceTile(dynamic raw) {
    final m = raw is Map ? raw : {};
    final chunkId = m['chunk_id']?.toString() ?? '';
    final text = m['text']?.toString() ?? '';

    return SectionCard(
      child: ListTile(
        contentPadding: EdgeInsets.zero,
        title: Text(
          chunkId.isEmpty ? 'Evidence' : chunkId,
          style: const TextStyle(fontWeight: FontWeight.w800),
        ),
        subtitle: Text(
          text.length > 140 ? '${text.substring(0, 140)}…' : text,
          maxLines: 3,
          overflow: TextOverflow.ellipsis,
        ),
        trailing: const Icon(Icons.open_in_full, color: AppColors.text2),
        onTap: text.isEmpty
            ? null
            : () => showDialog(
                context: context,
                builder: (_) => AlertDialog(
                  title: Text(chunkId.isEmpty ? 'Evidence' : chunkId),
                  content: SingleChildScrollView(child: Text(text)),
                  actions: [
                    TextButton(
                      onPressed: () => Navigator.pop(context),
                      child: const Text('Close'),
                    ),
                  ],
                ),
              ),
      ),
    );
  }
}
