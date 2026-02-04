import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/network/api_service.dart';
import '../../core/storage/app_state_provider.dart';
import '../../shared/widgets/app_scaffold.dart';
import '../../shared/widgets/brand_app_bar.dart';
import '../../shared/widgets/section_card.dart';
import '../../shared/widgets/status_banner.dart';
import '../../theme/app_colors.dart';
import '../chat/chat_screen.dart';
import 'document_context.dart';

class DocumentPipelineScreen extends StatefulWidget {
  final DocumentContext doc;

  const DocumentPipelineScreen({super.key, required this.doc});

  @override
  State<DocumentPipelineScreen> createState() => _DocumentPipelineScreenState();
}

class _DocumentPipelineScreenState extends State<DocumentPipelineScreen> {
  bool _running = false;
  String? _error;

  Future<void> _runStep(
    Future<void> Function(ApiService api) step,
    void Function() onSuccess,
  ) async {
    setState(() {
      _running = true;
      _error = null;
    });

    try {
      final baseUrl = context.read<AppStateProvider>().baseUrl;
      final api = ApiService(baseUrl);

      await step(api);
      onSuccess();

      if (!mounted) return;
      setState(() {});
    } catch (e) {
      if (!mounted) return;
      setState(() => _error = e.toString());
    } finally {
      if (mounted) setState(() => _running = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final doc = widget.doc;
    final canChat = doc.indexed && doc.bm25Indexed;

    return AppScaffold(
      appBar: BrandAppBar(
        title: 'Document Pipeline',
        subtitle: doc.originalFilename,
      ),
      body: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SectionCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Selected File',
                  style: TextStyle(fontWeight: FontWeight.w900),
                ),
                const SizedBox(height: 8),
                Text(
                  doc.originalFilename,
                  style: const TextStyle(color: AppColors.text2),
                ),
                const SizedBox(height: 8),
                Text(
                  'Stored: ${doc.storedFilename}',
                  style: const TextStyle(color: AppColors.text3, fontSize: 12),
                ),
              ],
            ),
          ),

          const SizedBox(height: 12),

          if (_running) const LinearProgressIndicator(),
          if (_error != null) ...[
            const SizedBox(height: 12),
            StatusBanner.error(_error!),
          ],

          const SizedBox(height: 12),

          _step(
            index: 1,
            title: 'Extract text',
            desc: 'Parse & extract content from the uploaded file.',
            done: doc.extracted,
            enabled: true,
            onRun: () => _runStep(
              (api) => api.extract(doc.storedFilename),
              () => doc.extracted = true,
            ),
          ),
          _step(
            index: 2,
            title: 'Chunk document',
            desc: 'Split into semantic chunks for retrieval.',
            done: doc.chunked,
            enabled: doc.extracted,
            onRun: () => _runStep(
              (api) => api.chunk(doc.storedFilename),
              () => doc.chunked = true,
            ),
          ),
          _step(
            index: 3,
            title: 'Vector index',
            desc: 'Build FAISS embedding index for semantic search.',
            done: doc.indexed,
            enabled: doc.chunked,
            onRun: () => _runStep(
              (api) => api.index(doc.storedFilename),
              () => doc.indexed = true,
            ),
          ),
          _step(
            index: 4,
            title: 'BM25 index',
            desc: 'Build keyword index for hybrid retrieval.',
            done: doc.bm25Indexed,
            enabled: doc.chunked,
            onRun: () => _runStep(
              (api) => api.bm25Index(doc.storedFilename),
              () => doc.bm25Indexed = true,
            ),
          ),

          const Spacer(),

          SizedBox(
            width: double.infinity,
            child: ElevatedButton.icon(
              onPressed: canChat
                  ? () {
                      context.read<AppStateProvider>().setStoredFilename(
                        doc.storedFilename,
                      );
                      Navigator.pushReplacement(
                        context,
                        MaterialPageRoute(builder: (_) => const ChatScreen()),
                      );
                    }
                  : null,
              icon: const Icon(Icons.chat_bubble_outline),
              label: Text(canChat ? 'Start Chat' : 'Complete indexing to chat'),
            ),
          ),
        ],
      ),
    );
  }

  Widget _step({
    required int index,
    required String title,
    required String desc,
    required bool done,
    required bool enabled,
    required VoidCallback onRun,
  }) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: SectionCard(
        child: Row(
          children: [
            Container(
              width: 34,
              height: 34,
              alignment: Alignment.center,
              decoration: BoxDecoration(
                color: done
                    ? AppColors.success.withOpacity(0.15)
                    : AppColors.surface,
                borderRadius: BorderRadius.circular(12),
                border: Border.all(
                  color: done
                      ? AppColors.success.withOpacity(0.5)
                      : AppColors.border,
                ),
              ),
              child: done
                  ? const Icon(Icons.check, color: AppColors.success)
                  : Text(
                      '$index',
                      style: const TextStyle(fontWeight: FontWeight.w900),
                    ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: const TextStyle(fontWeight: FontWeight.w900),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    desc,
                    style: const TextStyle(
                      color: AppColors.text2,
                      fontSize: 12,
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(width: 10),
            ElevatedButton(
              onPressed: (!enabled || done || _running) ? null : onRun,
              child: const Text('Run'),
            ),
          ],
        ),
      ),
    );
  }
}
