import 'package:flutter/material.dart';
import '../../theme/app_colors.dart';

class ChatBubble extends StatelessWidget {
  final bool isUser;
  final String text;

  const ChatBubble({super.key, required this.isUser, required this.text});

  @override
  Widget build(BuildContext context) {
    final bg = isUser ? AppColors.primary2.withOpacity(0.35) : AppColors.card;
    final border = isUser
        ? AppColors.primary.withOpacity(0.55)
        : AppColors.border;

    return Align(
      alignment: isUser ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        constraints: const BoxConstraints(maxWidth: 420),
        margin: const EdgeInsets.symmetric(vertical: 6),
        padding: const EdgeInsets.all(12),
        decoration: BoxDecoration(
          color: bg,
          borderRadius: BorderRadius.circular(16),
          border: Border.all(color: border),
        ),
        child: Text(text),
      ),
    );
  }
}
