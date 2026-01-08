import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Shield, CheckCircle, Clock, User, FileText, Milestone, 
  GitBranch, Users, Download, ExternalLink, ChevronDown, ChevronUp,
  Award, Calendar, Hash
} from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Separator } from '@/components/ui/separator';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog';
import { apiGet } from '@/lib/api';
import { Loader2 } from 'lucide-react';

interface BlockchainProof {
  success: boolean;
  tx_hash?: string;
  block_number?: number;
  content_hash?: string;
  timestamp?: string;
  verified?: boolean;
  mode?: string;
}

interface HistoryEntry {
  id: string;
  action: string;
  action_type: string;
  user_id: string;
  user_name: string;
  timestamp: string;
  details: Record<string, unknown>;
  blockchain_proof?: BlockchainProof;
}

interface ProjectHistoryTimelineProps {
  projectId: string;
}

export const ProjectHistoryTimeline: React.FC<ProjectHistoryTimelineProps> = ({ projectId }) => {
  const [history, setHistory] = useState<HistoryEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [expandedEntries, setExpandedEntries] = useState<Set<string>>(new Set());

  useEffect(() => {
    const fetchHistory = async () => {
      setLoading(true);
      try {
        const response = await apiGet(`/projects/${projectId}/history`);
        if (response.ok) {
          const data = await response.json();
          setHistory(data.history || []);
        }
      } catch (error) {
        console.error('Error fetching project history:', error);
      } finally {
        setLoading(false);
      }
    };

    if (projectId) {
      fetchHistory();
    }
  }, [projectId]);

  const toggleExpanded = (entryId: string) => {
    setExpandedEntries(prev => {
      const newSet = new Set(prev);
      if (newSet.has(entryId)) {
        newSet.delete(entryId);
      } else {
        newSet.add(entryId);
      }
      return newSet;
    });
  };

  const getActionIcon = (actionType: string) => {
    switch (actionType) {
      case 'creation':
        return <GitBranch className="w-5 h-5 text-blue-600" />;
      case 'contribution':
        return <FileText className="w-5 h-5 text-green-600" />;
      case 'milestone':
        return <Milestone className="w-5 h-5 text-purple-600" />;
      case 'collaboration':
        return <Users className="w-5 h-5 text-orange-600" />;
      default:
        return <Clock className="w-5 h-5 text-gray-600" />;
    }
  };

  const getActionColor = (actionType: string) => {
    switch (actionType) {
      case 'creation':
        return 'border-blue-500 bg-blue-500/10';
      case 'contribution':
        return 'border-green-500 bg-green-500/10';
      case 'milestone':
        return 'border-purple-500 bg-purple-500/10';
      case 'collaboration':
        return 'border-orange-500 bg-orange-500/10';
      default:
        return 'border-gray-500 bg-gray-500/10';
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getActionTitle = (action: string) => {
    return action
      .split('_')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
      .join(' ');
  };

  if (loading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Clock className="w-5 h-5" />
            Project Timeline
          </CardTitle>
          <CardDescription>
            Complete history with blockchain verification
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-center py-12">
            <Loader2 className="w-8 h-8 animate-spin text-muted-foreground" />
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Clock className="w-5 h-5" />
          Project Timeline
          <Badge variant="outline" className="ml-2">
            {history.length} {history.length === 1 ? 'Entry' : 'Entries'}
          </Badge>
        </CardTitle>
        <CardDescription>
          Complete chronological history with blockchain-verified proofs for IP protection
        </CardDescription>
      </CardHeader>
      <CardContent>
        {history.length === 0 ? (
          <Alert>
            <Clock className="h-4 w-4" />
            <AlertTitle>No History Yet</AlertTitle>
            <AlertDescription>
              Project history will appear here as team members make contributions
            </AlertDescription>
          </Alert>
        ) : (
          <div className="relative space-y-6">
            {/* Timeline Line */}
            <div className="absolute left-6 top-0 bottom-0 w-0.5 bg-gradient-to-b from-primary/50 via-primary/30 to-transparent" />

            {history.map((entry, index) => (
              <motion.div
                key={entry.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: 0.3, delay: index * 0.05 }}
                className="relative pl-14"
              >
                {/* Timeline Node */}
                <div className={`absolute left-3 top-3 w-6 h-6 rounded-full border-2 flex items-center justify-center ${getActionColor(entry.action_type)}`}>
                  {getActionIcon(entry.action_type)}
                </div>

                <Card className="hover-lift border-l-4" style={{ borderLeftColor: getActionColor(entry.action_type).split(' ')[0].split('-')[1] }}>
                  <CardContent className="pt-6">
                    <div className="flex items-start justify-between mb-3">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-1">
                          <h4 className="font-semibold text-base">
                            {getActionTitle(entry.action)}
                          </h4>
                          {entry.blockchain_proof?.verified && (
                            <Badge variant="outline" className="gap-1 border-green-500/50 bg-green-500/10">
                              <Shield className="w-3 h-3 text-green-600" />
                              <span className="text-green-600 text-xs">Verified</span>
                            </Badge>
                          )}
                        </div>
                        <div className="flex items-center gap-4 text-sm text-muted-foreground">
                          <span className="flex items-center gap-1">
                            <User className="w-3 h-3" />
                            {entry.user_name}
                          </span>
                          <span className="flex items-center gap-1">
                            <Calendar className="w-3 h-3" />
                            {formatDate(entry.timestamp)}
                          </span>
                        </div>
                      </div>
                      
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => toggleExpanded(entry.id)}
                      >
                        {expandedEntries.has(entry.id) ? (
                          <ChevronUp className="w-4 h-4" />
                        ) : (
                          <ChevronDown className="w-4 h-4" />
                        )}
                      </Button>
                    </div>

                    {/* Entry Details */}
                    {entry.details && Object.keys(entry.details).length > 0 && (
                      <div className="mb-3 p-3 bg-accent/30 rounded-lg">
                        {Object.entries(entry.details).map(([key, value]) => (
                          <div key={key} className="text-sm">
                            <span className="font-medium">{key.replace(/_/g, ' ')}:</span>{' '}
                            <span className="text-muted-foreground">
                              {typeof value === 'object' ? JSON.stringify(value) : String(value)}
                            </span>
                          </div>
                        ))}
                      </div>
                    )}

                    {/* Blockchain Details (Expanded) */}
                    <AnimatePresence>
                      {expandedEntries.has(entry.id) && entry.blockchain_proof && (
                        <motion.div
                          initial={{ opacity: 0, height: 0 }}
                          animate={{ opacity: 1, height: 'auto' }}
                          exit={{ opacity: 0, height: 0 }}
                          className="space-y-2 pt-3 border-t"
                        >
                          <h5 className="font-semibold text-sm flex items-center gap-2">
                            <Shield className="w-4 h-4 text-green-600" />
                            Blockchain Proof
                          </h5>
                          
                          <div className="space-y-2 text-xs">
                            {entry.blockchain_proof.tx_hash && (
                              <div className="flex items-start gap-2">
                                <Hash className="w-3 h-3 mt-0.5 text-muted-foreground" />
                                <div className="flex-1">
                                  <span className="text-muted-foreground">Transaction Hash:</span>
                                  <code className="block mt-1 p-2 bg-accent/50 rounded text-xs break-all">
                                    {entry.blockchain_proof.tx_hash}
                                  </code>
                                </div>
                              </div>
                            )}

                            {entry.blockchain_proof.block_number && (
                              <div>
                                <span className="text-muted-foreground">Block Number:</span>{' '}
                                <span className="font-mono">{entry.blockchain_proof.block_number}</span>
                              </div>
                            )}

                            {entry.blockchain_proof.content_hash && (
                              <div className="flex items-start gap-2">
                                <Hash className="w-3 h-3 mt-0.5 text-muted-foreground" />
                                <div className="flex-1">
                                  <span className="text-muted-foreground">Content Hash (SHA-256):</span>
                                  <code className="block mt-1 p-2 bg-accent/50 rounded text-xs break-all">
                                    {entry.blockchain_proof.content_hash}
                                  </code>
                                </div>
                              </div>
                            )}

                            <div>
                              <span className="text-muted-foreground">Mode:</span>{' '}
                              <Badge variant="secondary" className="text-xs">
                                {entry.blockchain_proof.mode || 'unknown'}
                              </Badge>
                            </div>

                            {entry.blockchain_proof.mode === 'simulation' && (
                              <Alert className="mt-2">
                                <Clock className="h-3 w-3" />
                                <AlertDescription className="text-xs">
                                  Simulated blockchain timestamp for demonstration purposes
                                </AlertDescription>
                              </Alert>
                            )}
                          </div>
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </CardContent>
                </Card>
              </motion.div>
            ))}
          </div>
        )}

        {history.length > 0 && (
          <div className="mt-6 pt-6 border-t">
            <div className="flex items-center justify-between">
              <div className="text-sm text-muted-foreground">
                <strong>{history.filter(h => h.blockchain_proof?.verified).length}</strong> of{' '}
                <strong>{history.length}</strong> entries blockchain-verified
              </div>
              <Button variant="outline" size="sm" className="gap-2">
                <Download className="w-4 h-4" />
                Export Timeline
              </Button>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
};

export default ProjectHistoryTimeline;
