
import React from 'react';
import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { DashboardIcon, ReportIcon, AnalyticsIcon, SettingsIcon, ChevronLeftIcon, MenuIcon } from './icons';

interface NavItemProps {
  icon: React.ReactNode;
  label: string;
  active?: boolean;
  onClick: () => void;
  isCollapsed?: boolean;
}

const NavItem: React.FC<NavItemProps> = ({ icon, label, active, onClick, isCollapsed }) => {
  const baseClasses = "flex items-center p-3 my-2 space-x-4 rounded-lg transition-all duration-200 cursor-pointer w-full text-left transform";
  const activeClasses = "bg-brand-cyan/10 text-brand-cyan shadow-inner shadow-cyan-500/10";
  const inactiveClasses = "text-brand-slate hover:bg-brand-light-navy/50 hover:text-brand-lightest-slate hover:translate-x-1";
  
  return (
    <button onClick={onClick} className={`${baseClasses} ${active ? activeClasses : inactiveClasses}`} title={isCollapsed ? label : undefined}>
      {icon}
      {!isCollapsed && <span className="font-semibold">{label}</span>}
    </button>
  );
};

interface SidebarProps {
  activePage: string;
  setActivePage: (page: string) => void;
  isCollapsed?: boolean;
  onToggleCollapse?: () => void;
}

const Sidebar: React.FC<SidebarProps> = ({ activePage, setActivePage, isCollapsed = false, onToggleCollapse }) => {
  const pathname = usePathname();
  const router = useRouter();
  const isOnMainPage = pathname?.startsWith('/main') || pathname === '/';
  const isOnFeaturesPage = pathname?.startsWith('/features');

  const navItems = [
    { label: 'Dashboard', icon: <DashboardIcon /> },
    { label: 'Relatórios', icon: <ReportIcon /> },
    { label: 'Análises', icon: <AnalyticsIcon /> },
    { label: 'Configurações', icon: <SettingsIcon /> },
  ];

  const handleMainNavClick = (page: string) => {
    if (isOnFeaturesPage) {
      // If we're on a features page, navigate to /main first
      router.push('/main');
      // Store the target page in sessionStorage to restore after navigation
      sessionStorage.setItem('targetPage', page);
    } else {
      // If we're already on /main, just update the active page
      setActivePage(page);
    }
  };

  return (
    <div className={`hidden lg:block bg-brand-navy/75 backdrop-blur-xl border-r border-brand-cyan/40 h-screen sticky top-0 p-4 animate-subtle-glow transition-all duration-300 ${isCollapsed ? 'w-20' : 'w-64'}`}>
      <div className="flex items-center justify-between mb-10">
        <div className="flex items-center space-x-2 flex-1 min-w-0">
          <div className="w-10 h-10 bg-cyan-400/10 rounded-lg flex items-center justify-center border border-brand-cyan/20 flex-shrink-0">
            <svg className="w-6 h-6 text-brand-cyan" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg>
          </div>
          {!isCollapsed && <h1 className="text-xl font-bold text-brand-lightest-slate whitespace-nowrap">Nova Corrente</h1>}
        </div>
        {onToggleCollapse && (
          <button
            onClick={onToggleCollapse}
            className="p-1.5 rounded-lg hover:bg-brand-light-navy/50 text-brand-slate hover:text-brand-cyan transition-colors flex-shrink-0"
            title={isCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          >
            {isCollapsed ? <MenuIcon className="w-4 h-4" /> : <ChevronLeftIcon className="w-4 h-4" />}
          </button>
        )}
      </div>
      <nav>
        {navItems.map(item => (
          <NavItem
            key={item.label}
            icon={item.icon}
            label={item.label}
            active={activePage === item.label && isOnMainPage}
            onClick={() => handleMainNavClick(item.label)}
            isCollapsed={isCollapsed}
          />
        ))}
      </nav>
      {!isCollapsed && (
        <>
          <div className="mt-8 border-t border-brand-light-navy/50 pt-4">
            <p className="text-xs text-brand-slate mb-3 px-3 uppercase tracking-wider">ML Features</p>
            <nav className="space-y-1">
              {[
                { href: '/features/temporal', label: '📅 Temporal', icon: '📅' },
                { href: '/features/climate', label: '🌦️ Climate', icon: '🌦️' },
                { href: '/features/economic', label: '💰 Economic', icon: '💰' },
                { href: '/features/5g', label: '📡 5G', icon: '📡' },
                { href: '/features/lead-time', label: '⏱️ Lead Time', icon: '⏱️' },
                { href: '/features/sla', label: '🎯 SLA', icon: '🎯' },
                { href: '/features/hierarchical', label: '🏗️ Hierarchical', icon: '🏗️' },
                { href: '/features/categorical', label: '🏷️ Categorical', icon: '🏷️' },
                { href: '/features/business', label: '🏢 Business', icon: '🏢' },
                { href: '/features/towers', label: '🗼 Towers', icon: '🗼' },
              ].map((item) => {
                const isActive = pathname === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={`flex items-center p-2 rounded-lg text-sm transition-all duration-200 ${
                      isActive
                        ? 'bg-brand-cyan/10 text-brand-cyan shadow-inner shadow-cyan-500/10 font-semibold'
                        : 'text-brand-slate hover:bg-brand-light-navy/50 hover:text-brand-lightest-slate'
                    }`}
                  >
                    <span className="ml-3">{item.label}</span>
                  </Link>
                );
              })}
            </nav>
          </div>
          <div className="absolute bottom-3.5 left-3.5 right-3.5 p-3.5 rounded-lg glass-card text-center animate-subtle-glow">
            <h3 className="font-bold text-brand-lightest-slate text-sm">Upgrade to Pro</h3>
            <p className="text-xs text-brand-slate mt-1 mb-2.5">Get access to all features and advanced analytics.</p>
            <button className="w-full bg-brand-cyan text-brand-navy font-bold py-2 px-4 rounded-lg hover:bg-opacity-80 transition-all duration-300 shadow-lg shadow-brand-cyan/20 hover:shadow-brand-cyan/40">
                Upgrade
            </button>
          </div>
        </>
      )}
    </div>
  );
};

export default Sidebar;