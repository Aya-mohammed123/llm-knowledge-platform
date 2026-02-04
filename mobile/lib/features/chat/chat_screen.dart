import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/network/api_service.dart';
import '../../core/storage/app_state_provider.dart';
import '../../shared/widgets/app_scaffold.dart';
import '../../shared/widgets/brand_app_bar.dart';
import '../../shared/widgets/chat_bubble.dart';
import '../../shared/widgets/status_banner.dart';
import '../../theme/app_colors.dart';
import 'chat_models.dart';

class ChatScreen extends StatefulWidget {
  const ChatScreen({super.key});

  @override
  State<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends State<ChatScreen> {
  final _controller = TextEditingController();
  final _scrollController = ScrollController();

  final List<ChatMessage> _messages = [];
  bool _sending = false;
  String? _errorInline;

  @override
  void dispose() {
    _controller.dispose();
    _scrollController.dispose();
    super.dispose();
  }

  void _scrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!_scrollController.hasClients) return;
      _scrollController.animateTo(
        _scrollController.position.maxScrollExtent,
        duration: const Duration(milliseconds: 250),
        curve: Curves.easeOut,
      );
    });
  }

  Future<void> _send() async {
    final text = _controller.text.trim();
    if (text.isEmpty || _sending) return;

    final appState = context.read<AppStateProvider>();
    final storedFilename = appState.storedFilename;

    if (storedFilename.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Upload/select a document first.')),
      );
      return;
    }

    setState(() {
      _sending = true;
      _errorInline = null;
      _messages.add(ChatMessage(role: ChatRole.user, text: text));
    });
    _controller.clear();
    _scrollToBottom();

    try {
      final api = ApiService(appState.baseUrl);
      final res = await api.chat(
        storedFilename: storedFilename,
        query: text,
        topK: 5,
        dim: 1024,
        alpha: 0.6,
        faissK: 20,
        bm25K: 20,
      );

      final answer = (res['answer'] ?? '').toString();

      setState(() {
        _messages.add(
          ChatMessage(
            role: ChatRole.assistant,
            text: answer.isEmpty ? '(empty answer)' : answer,
          ),
        );
        _sending = false;
      });
      _scrollToBottom();
    } catch (e) {
      setState(() {
        _sending = false;
        _errorInline = 'Chat failed: $e';
      });

      // UX: return message to input
      _controller.text = text;
    }
  }

  @override
  Widget build(BuildContext context) {
    final storedFilename = context.watch<AppStateProvider>().storedFilename;

    return AppScaffold(
      appBar: BrandAppBar(
        title: 'RAG Chat',
        subtitle: storedFilename.isEmpty
            ? 'No document selected'
            : 'Doc: $storedFilename',
      ),
      body: Column(
        children: [
          if (_errorInline != null) ...[
            StatusBanner.error(_errorInline!),
            const SizedBox(height: 12),
          ],

          Expanded(
            child: ListView.builder(
              controller: _scrollController,
              padding: EdgeInsets.zero,
              itemCount: _messages.length + (_sending ? 1 : 0),
              itemBuilder: (context, index) {
                if (_sending && index == _messages.length) {
                  return const _TypingBubble();
                }

                final msg = _messages[index];
                return ChatBubble(
                  isUser: msg.role == ChatRole.user,
                  text: msg.text,
                );
              },
            ),
          ),

          const SizedBox(height: 10),

          Container(
            decoration: BoxDecoration(
              color: AppColors.card,
              borderRadius: BorderRadius.circular(18),
              border: Border.all(color: AppColors.border),
            ),
            padding: const EdgeInsets.all(10),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _controller,
                    textInputAction: TextInputAction.send,
                    onSubmitted: (_) => _send(),
                    minLines: 1,
                    maxLines: 4,
                    decoration: const InputDecoration(
                      hintText: 'Ask about your document...',
                    ),
                  ),
                ),
                const SizedBox(width: 10),
                IconButton.filled(
                  onPressed: _sending ? null : _send,
                  icon: Icon(_sending ? Icons.hourglass_top : Icons.send),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _TypingBubble extends StatelessWidget {
  const _TypingBubble();

  @override
  Widget build(BuildContext context) {
    return Align(
      alignment: Alignment.centerLeft,
      child: Container(
        margin: const EdgeInsets.symmetric(vertical: 6),
        padding: const EdgeInsets.all(12),
        decoration: BoxDecoration(
          color: AppColors.card,
          borderRadius: BorderRadius.circular(16),
          border: Border.all(color: AppColors.border),
        ),
        child: const Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            SizedBox(
              width: 16,
              height: 16,
              child: CircularProgressIndicator(strokeWidth: 2),
            ),
            SizedBox(width: 10),
            Text('Thinking...'),
          ],
        ),
      ),
    );
  }
}
