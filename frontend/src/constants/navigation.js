import {
  Sparkles,
  FolderGit2,
  LayoutDashboard,
  Network,
  GitBranch,
  Bug,
  History,
  GraduationCap,
} from 'lucide-react'

export const NAVIGATION = [
  {
    id: 'workspace',
    label: 'Ask AI',
    path: '/',
    icon: Sparkles,
    description: 'Ask anything about your project.',
    group: 'workspace',
  },
  {
    id: 'repositories',
    label: 'My Projects',
    path: '/repositories',
    icon: FolderGit2,
    description: 'Add or manage your coding projects.',
    group: 'workspace',
    phase: '15.4',
  },
  {
    id: 'overview',
    label: 'Understand Project',
    path: '/overview',
    icon: LayoutDashboard,
    description: 'Understand what your project does.',
    group: 'explore',
    phase: '15.6',
  },
  {
    id: 'onboarding',
    label: 'Learn This Project',
    path: '/onboarding',
    icon: GraduationCap,
    description: 'Learn your project step by step.',
    group: 'explore',
    phase: '15.10',
  },
  {
    id: 'dependencies',
    label: 'File Connections',
    path: '/dependencies',
    icon: Network,
    description: 'See how your project files work together.',
    group: 'explore',
    phase: '15.6',
  },
  {
    id: 'bug',
    label: 'Fix an Error',
    path: '/bug-investigator',
    icon: Bug,
    description: 'Understand errors and how to fix them.',
    group: 'intelligence',
    phase: '15.8',
  },
  {
    id: 'impact',
    label: 'Check Code Changes',
    path: '/impact',
    icon: GitBranch,
    description: 'Find out what might break if you change code.',
    group: 'intelligence',
    phase: '15.7',
  },
  {
    id: 'memory',
    label: 'Project History',
    path: '/memory',
    icon: History,
    description: 'Understand previous changes and decisions.',
    group: 'intelligence',
    phase: '15.9',
  },
]

export const NAVIGATION_GROUPS = [
  {
    id: 'workspace',
    label: 'GET STARTED',
  },
  {
    id: 'explore',
    label: 'LEARN & EXPLORE',
  },
  {
    id: 'intelligence',
    label: 'DEVELOPER TOOLS',
  },
]