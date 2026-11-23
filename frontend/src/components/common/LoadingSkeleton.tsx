import React from 'react';

export const LoadingSkeleton: React.FC = () => {
  return (
    <div className="space-y-6 animate-pulse">
      {/* Overview Cards Skeleton */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="bg-slate-900 border border-slate-800/80 rounded-2xl p-5 h-44 flex flex-col justify-between">
            <div className="flex justify-between items-center">
              <div className="h-4 bg-slate-800 rounded w-1/3"></div>
              <div className="h-4 bg-slate-800 rounded w-1/4"></div>
            </div>
            <div className="h-10 bg-slate-800/80 rounded w-1/2 my-2"></div>
            <div className="h-3 bg-slate-800 rounded w-3/4"></div>
            <div className="h-2 bg-slate-800/60 rounded w-full mt-3"></div>
          </div>
        ))}
      </div>

      {/* Breakdown Skeleton */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="bg-slate-900 border border-slate-800/80 rounded-2xl p-5 h-40 flex flex-col justify-between">
            <div className="flex items-center space-x-3">
              <div className="w-9 h-9 rounded-xl bg-slate-800"></div>
              <div className="space-y-1.5 flex-1">
                <div className="h-4 bg-slate-800 rounded w-1/3"></div>
                <div className="h-3 bg-slate-800/60 rounded w-2/3"></div>
              </div>
            </div>
            <div className="h-8 bg-slate-800/50 rounded w-full my-2"></div>
            <div className="h-3 bg-slate-800/40 rounded w-1/2"></div>
          </div>
        ))}
      </div>
    </div>
  );
};

