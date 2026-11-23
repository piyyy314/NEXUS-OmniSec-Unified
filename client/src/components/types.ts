// Shared type bridge for component-local imports.
export * from "../types";

export interface HoneypotLogEntry {
  id: string;
  service: string;
  port: number;
  action: string;
  timestamp: string;
  blocked: boolean;
  sourceIp: string;
  sourcePort?: number;
  firewallRule?: string;
  credentials?: { username?: string; password?: string };
  command?: string;
  payload?: string;
}

export interface FirewallRule {
  id: string;
  ip: string;
  reason: string;
  commandExecuted: string;
  executionStatus: string;
  firewallTool: string;
  packetsDropped: number;
  bannedAt: string;
}

export interface HoneypotStatus {
  sshOnline: boolean;
  sshPort: number;
  telnetOnline: boolean;
  telnetPort: number;
  webTrapsOnline: boolean;
  totalConnectionsCaught: number;
  totalCredentialsHarvested: number;
  totalMaliciousCommands: number;
  bannedIpsCount: number;
  autoBlockEnabled: boolean;
}

export interface InspectedPacket {
  id: string;
  packetNumber: number;
  timeOffset: number;
  timestamp: string;
  sourceIp: string;
  sourcePort: number;
  destIp: string;
  destPort: number;
  protocol: "SSHv2" | "TELNET" | "HTTP" | "TCP" | "SATCOM" | "DNS";
  length: number;
  tcpFlags: string[];
  seqNumber: number;
  ackNumber: number;
  windowSize: number;
  threatLevel: "INFO" | "WARN" | "CRITICAL";
  honeypotService: "SSH" | "TELNET" | "WEB" | "SATCOM" | "TCP_PROBE";
  info: string;
  payloadUtf8: string;
  rawBytesHex: string;
  dissectorData: {
    ethernet: { srcMac: string; destMac: string; ethType: string };
    ip: { version: number; headerLen: number; ttl: number; protocolNum: number; checksum: string };
    tcp: { flagsHex: string; options: string };
    honeypotMetadata: {
      trapName: string;
      credentialsCaptured?: { username?: string; password?: string };
      commandInjected?: string;
      firewallAction: "BLOCKED_IPTABLES" | "HONEYPOT_DECOY_CAPTURED" | "NOMINAL";
      mitreAttackTactic: string;
    };
  };
}

export type SysCallAlert = Record<string, any>;
export type ArchivedThreat = Record<string, any>;
export type EbpfRule = Record<string, any>;
export type TeePlatform = string;
export type EnclaveMeasurement = Record<string, any>;
export type SealedKeyVaultItem = Record<string, any>;
export type AttestationQuote = Record<string, any>;
export type PeFileMetadata = Record<string, any>;
export type PeSection = Record<string, any>;
export type SymbolicPath = Record<string, any>;
export type SymbolicVariable = Record<string, any>;

export interface GeneratedKey {
  id: string;
  algorithmName: string;
  algorithmType: "KEM" | "Signature";
  timestamp: string;
  publicKeyHex: string;
  privateKeyHex: string;
  keySizeBits: number;
  entropyBits: number;
  nistLevel: number;
  generationSpeedMs: number;
  estimatedLifetime: string;
  quantumCrackResistance: string;
}

export interface LogEntry {
  id: string;
  timestamp: string;
  component: string;
  message: string;
  level: "INFO" | "SECURE" | "WARN" | "CRITICAL" | "COUNTER";
  threatType?: string;
}

export type ThreatScenarioType = string;

export interface SocLogEvent {
  id: string;
  timestamp: string;
  type: "INFO" | "BLOCK" | "ALERT" | "RESTORE" | "WARN" | "SECURE" | "CRITICAL" | "PQC";
  message: string;
  source: string;
  severity: "low" | "medium" | "high" | "critical";
}

export interface HoneypotHit {
  id: string;
  time: string;
  ip: string;
  port: number;
  service: string;
  action: string;
}

export interface FimRecord {
  id: string;
  time: string;
  file: string;
  action: string;
  oldHash: string;
  newHash: string;
}

export interface AnomalyRecord {
  id: string;
  time: string;
  packetSize: number;
  durationMs: number;
  anomalyScore: number;
  status: string;
}

export type AppTrack = "defense" | "quantum" | "vault" | "docs";

export interface QuantumNodeMetrics {
  nodeId: string;
  quadrant: string;
  qubitCount: number;
  entropyBits: number;
  maxBondDim: number;
  status: string;
  executionTimeMs: number;
}
