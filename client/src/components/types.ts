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
