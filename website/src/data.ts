import index from '../../index/index.json';

export type RegistryPackage = {
  name: string;
  normalized_name: string;
  description: string;
  latest_version: string | null;
  compatibility: { status: string; [key: string]: unknown };
  keywords: string[];
  manifest: string;
  versions: string;
  repository: string;
};

export const packages = (index.packages ?? []) as RegistryPackage[];
export const registryCount = packages.length;
