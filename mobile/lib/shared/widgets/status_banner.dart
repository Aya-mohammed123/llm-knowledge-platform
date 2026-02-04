import 'package:flutter/material.dart';
import '../../theme/app_colors.dart';

class StatusBanner extends StatelessWidget {
  final String text;
  final Color color;
  final IconData icon;

  const StatusBanner.error(this.text, {super.key})
    : color = AppColors.error,
      icon = Icons.error_outline;

  const StatusBanner.success(this.text, {super.key})
    : color = AppColors.success,
      icon = Icons.check_circle_outline;

  const StatusBanner.warning(this.text, {super.key})
    : color = AppColors.warning,
      icon = Icons.warning_amber_outlined;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: color.withOpacity(0.12),
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: color.withOpacity(0.35)),
      ),
      child: Row(
        children: [
          Icon(icon, color: color),
          const SizedBox(width: 10),
          Expanded(
            child: Text(
              text,
              style: TextStyle(color: color, fontWeight: FontWeight.w600),
            ),
          ),
        ],
      ),
    );
  }
}
