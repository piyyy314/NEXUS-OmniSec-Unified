export type ModuleId =
  | 'dns'
  | 'rf_spectrum'
  | 'dsss'
  | 'packet_smith'
  | 'log_scrubber'
  | 'ids_heuristics'
  | 'port_prober'
  | 'base58'
  | 'file_extractor'
  | 'array_formatter'
  | 'satcom_telemetry'
  | 'crypto_vault';

export interface ModuleInfo {
  id: ModuleId;
  name: string;
  shortLabel: string;
  category: 'Signals' | 'Network L3/L4' | 'Defense' | 'Crypto' | 'Diagnostics';
  description: string;
  badge?: string;
  iconName: string;
}

export interface DnsParsedResult {
  transactionId: string;
  queryResponse: 'QUERY' | 'RESPONSE';
  opCode: string;
  responseCode: string;
  truncated: boolean;
  recursionDesired: boolean;
  recursionAvailable: boolean;
  questionsCount: number;
  answersCount: number;
  authorityCount: number;
  additionalCount: number;
  domainName: string;
  queryType: string;
  queryClass: string;
  rawHex: string;
}

export interface IdsRule {
  id: string;
  name: string;
  pattern: RegExp;
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  description: string;
}


export interface AlgorithmInfo {
  id: string;
  name: string;
  type: "KEM" | "Signature";
  description: string;
  nistLevel: number;
  pubKeySize: string;
  privKeySize: string;
  estimatedStrength: string;
}

export interface CodeArtifact {
  id: string;
  title: string;
  filename: string;
  language: string;
  category: string;
  version: string;
  description: string;
  prerequisites: string[];
  executionCommand: string;
  keyFeatures: string[];
  mathematicalFoundations?: string[];
  code: string;
}

export interface AuditVulnerability {
  algorithm: string;
  severity: string;
  threat: string;
  lineMatch: string;
  pqcReplacement: string;
  mitigationSteps: string;
  pqcReplacementCode: string;
  isRemediated: boolean;
}

export interface AuditResult {
  isVulnerable: boolean;
  overallRiskScore: number;
  remediationSummary: string;
  vulnerabilities: AuditVulnerability[];
}

export interface AuditHistoryEntry {
  id: string;
  snippetName: string;
  timestamp: string;
  rawTimestamp: number;
  initialVulnerabilitiesCount: number;
  overallRiskScore: number;
  remediationsPerformed: string[];
  vulnerabilities: AuditVulnerability[];
}

export interface VulnerabilityTimelinePoint {
  id: string;
  timestamp: string;
  phase: string;
  timeOffset: string;
  label: string;
  riskScore: number;
  criticalCount: number;
  highCount: number;
  remediatedCount: number;
  totalVulnerabilities?: number;
  activeAlgorithms?: string[];
  status: string;
}

export * from "./satexpert_types";
