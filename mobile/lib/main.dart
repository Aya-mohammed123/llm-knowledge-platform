import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import 'core/storage/app_prefs.dart';
import 'core/storage/app_state_provider.dart';
import 'features/agent/agent_chat_screen.dart';
import 'features/documents/upload_screen.dart';
import 'features/metrics/metrics_screen.dart';
import 'features/server_config/server_config_screen.dart';
import 'shared/widgets/app_scaffold.dart';
import 'shared/widgets/brand_app_bar.dart';
import 'shared/widgets/section_card.dart';
import 'theme/app_assets.dart';
import 'theme/app_colors.dart';
import 'theme/app_theme.dart';

void main() {
  runApp(const RAGApp());
}

class RAGApp extends StatelessWidget {
  const RAGApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        ChangeNotifierProvider(
          create: (_) => AppStateProvider(AppPrefs())..init(),
        ),
      ],
      child: MaterialApp(
        debugShowCheckedModeBanner: false,
        title: 'RAG Austria',
        theme: AppTheme.dark(),
        home: const _Bootstrap(),
      ),
    );
  }
}

class _Bootstrap extends StatelessWidget {
  const _Bootstrap();

  @override
  Widget build(BuildContext context) {
    final appState = context.watch<AppStateProvider>();

    if (!appState.ready) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }

    return AppScaffold(
      appBar: const BrandAppBar(
        title: 'RAG Austria',
        subtitle: 'Chat • Agents • Documents • Metrics',
      ),
      body: ListView(
        children: [
          SectionCard(
            child: Row(
              children: [
                ClipRRect(
                  borderRadius: BorderRadius.circular(16),
                  child: Container(
                    color: AppColors.surface,
                    padding: const EdgeInsets.all(12),
                    child: Image.asset(AppAssets.logo, width: 56, height: 56),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text(
                        'Workspace',
                        style: TextStyle(fontWeight: FontWeight.w900),
                      ),
                      const SizedBox(height: 6),
                      Text(
                        'Base URL: ${appState.baseUrl}',
                        style: const TextStyle(
                          color: AppColors.text2,
                          fontSize: 12,
                        ),
                      ),
                      const SizedBox(height: 6),
                      Text(
                        appState.storedFilename.isEmpty
                            ? 'No document selected'
                            : 'Selected: ${appState.storedFilename}',
                        style: const TextStyle(
                          color: AppColors.text3,
                          fontSize: 12,
                        ),
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),

          const SizedBox(height: 12),

          SectionCard(
            padding: EdgeInsets.zero,
            child: Column(
              children: [
                ActionTile(
                  icon: Icons.settings_ethernet,
                  title: 'Server Config',
                  subtitle: 'Change base URL and test connectivity',
                  onTap: () => Navigator.push(
                    context,
                    MaterialPageRoute(
                      builder: (_) => const ServerConfigScreen(),
                    ),
                  ),
                ),
                const Divider(height: 1),
                ActionTile(
                  icon: Icons.cloud_upload_outlined,
                  title: 'Upload Document',
                  subtitle: 'Upload + run pipeline steps (extract/chunk/index)',
                  onTap: () => Navigator.push(
                    context,
                    MaterialPageRoute(builder: (_) => const UploadScreen()),
                  ),
                ),
                const Divider(height: 1),
                ActionTile(
                  icon: Icons.smart_toy_outlined,
                  title: 'Agent Chat',
                  subtitle: 'Multi-step agent reasoning over your document',
                  onTap: () => Navigator.push(
                    context,
                    MaterialPageRoute(builder: (_) => const AgentChatScreen()),
                  ),
                ),
                const Divider(height: 1),
                ActionTile(
                  icon: Icons.query_stats_outlined,
                  title: 'Metrics',
                  subtitle: 'View backend metrics output',
                  onTap: () => Navigator.push(
                    context,
                    MaterialPageRoute(builder: (_) => const MetricsScreen()),
                  ),
                ),
              ],
            ),
          ),

          const SizedBox(height: 14),

          const Text(
            'Tip: Upload a document → Run pipeline → Start Chat.',
            style: TextStyle(color: AppColors.text2, fontSize: 12),
          ),
        ],
      ),
    );
  }
}
