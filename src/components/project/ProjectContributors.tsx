import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  Shield, User, Award, TrendingUp, Download, 
  CheckCircle, Clock, Hash, ExternalLink
} from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog';
import { Separator } from '@/components/ui/separator';
import { apiGet } from '@/lib/api';
import { Loader2 } from 'lucide-react';

interface BlockchainProof {
  tx_hash: string;
  timestamp: string;
  verified: boolean;
}

interface Contribution {
  action: string;
  timestamp: string;
  details: Record<string, unknown>;
}

interface Contributor {
  user_id: string;
  user_name: string;
  user_email: string;
  role: string;
  joined_at: string;
  contribution_count: number;
  contribution_percentage: number;
  contributions: Contribution[];
  blockchain_proofs: BlockchainProof[];
}

interface ProjectContributorsProps {
  projectId: string;
}

export const ProjectContributors: React.FC<ProjectContributorsProps> = ({ projectId }) => {
  const [contributors, setContributors] = useState<Contributor[]>([]);
  const [totalContributions, setTotalContributions] = useState(0);
  const [loading, setLoading] = useState(true);
  const [selectedContributor, setSelectedContributor] = useState<Contributor | null>(null);

  useEffect(() => {
    const fetchContributions = async () => {
      setLoading(true);
      try {
        const response = await apiGet(`/projects/${projectId}/contributions`);
        if (response.ok) {
          const data = await response.json();
          setContributors(data.contributors || []);
          setTotalContributions(data.total_contributions || 0);
        }
      } catch (error) {
        console.error('Error fetching contributions:', error);
      } finally {
        setLoading(false);
      }
    };

    if (projectId) {
      fetchContributions();
    }
  }, [projectId]);

  const getInitials = (name: string) => {
    return name
      .split(' ')
      .map(part => part[0])
      .join('')
      .toUpperCase()
      .slice(0, 2);
  };

  const getRoleColor = (role: string) => {
    switch (role.toLowerCase()) {
      case 'admin':
        return 'bg-red-500/10 text-red-600 border-red-500/50';
      case 'editor':
        return 'bg-blue-500/10 text-blue-600 border-blue-500/50';
      case 'viewer':
        return 'bg-gray-500/10 text-gray-600 border-gray-500/50';
      default:
        return 'bg-green-500/10 text-green-600 border-green-500/50';
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  if (loading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Award className="w-5 h-5" />
            Contributor Breakdown
          </CardTitle>
          <CardDescription>
            IP ownership distribution with blockchain verification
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
          <Award className="w-5 h-5" />
          Contributor Breakdown
          <Badge variant="outline" className="ml-2">
            {contributors.length} {contributors.length === 1 ? 'Member' : 'Members'}
          </Badge>
        </CardTitle>
        <CardDescription>
          IP ownership distribution based on blockchain-verified contributions
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        {/* Summary */}
        <div className="grid grid-cols-3 gap-4 p-4 bg-accent/30 rounded-lg">
          <div className="text-center">
            <div className="text-2xl font-bold">{totalContributions}</div>
            <div className="text-xs text-muted-foreground">Total Contributions</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold">{contributors.length}</div>
            <div className="text-xs text-muted-foreground">Team Members</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-green-600">
              {contributors.reduce((sum, c) => sum + c.blockchain_proofs.length, 0)}
            </div>
            <div className="text-xs text-muted-foreground">Verified Proofs</div>
          </div>
        </div>

        {/* Contributors List */}
        <div className="space-y-4">
          {contributors
            .sort((a, b) => b.contribution_percentage - a.contribution_percentage)
            .map((contributor, index) => (
              <motion.div
                key={contributor.user_id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3, delay: index * 0.05 }}
              >
                <Card className="hover-lift">
                  <CardContent className="pt-6">
                    <div className="flex items-start gap-4">
                      {/* Avatar */}
                      <Avatar className="w-12 h-12">
                        <AvatarFallback className="bg-primary/10 text-primary font-semibold">
                          {getInitials(contributor.user_name)}
                        </AvatarFallback>
                      </Avatar>

                      {/* Info */}
                      <div className="flex-1 space-y-3">
                        <div className="flex items-start justify-between">
                          <div>
                            <h4 className="font-semibold flex items-center gap-2">
                              {contributor.user_name}
                              {contributor.blockchain_proofs.length > 0 && (
                                <Badge variant="outline" className="gap-1 border-green-500/50 bg-green-500/10">
                                  <Shield className="w-3 h-3 text-green-600" />
                                  <span className="text-green-600 text-xs">
                                    {contributor.blockchain_proofs.length} Verified
                                  </span>
                                </Badge>
                              )}
                            </h4>
                            <p className="text-sm text-muted-foreground">{contributor.user_email}</p>
                          </div>
                          <Badge variant="outline" className={getRoleColor(contributor.role)}>
                            {contributor.role}
                          </Badge>
                        </div>

                        {/* Contribution Stats */}
                        <div className="space-y-2">
                          <div className="flex items-center justify-between text-sm">
                            <span className="text-muted-foreground">
                              {contributor.contribution_count} contributions
                            </span>
                            <span className="font-semibold text-primary">
                              {contributor.contribution_percentage.toFixed(1)}% ownership
                            </span>
                          </div>
                          <Progress value={contributor.contribution_percentage} className="h-2" />
                        </div>

                        {/* Actions */}
                        <div className="flex items-center gap-2">
                          <Dialog>
                            <DialogTrigger asChild>
                              <Button
                                variant="outline"
                                size="sm"
                                onClick={() => setSelectedContributor(contributor)}
                                className="gap-2"
                              >
                                <TrendingUp className="w-3 h-3" />
                                View Details
                              </Button>
                            </DialogTrigger>
                            <DialogContent className="max-w-2xl max-h-[80vh] overflow-y-auto">
                              <DialogHeader>
                                <DialogTitle className="flex items-center gap-2">
                                  <User className="w-5 h-5" />
                                  {contributor.user_name}'s Contributions
                                </DialogTitle>
                                <DialogDescription>
                                  Detailed contribution history with blockchain verification
                                </DialogDescription>
                              </DialogHeader>

                              <div className="space-y-4">
                                {/* Summary */}
                                <div className="grid grid-cols-2 gap-4">
                                  <div className="p-4 bg-accent/30 rounded-lg">
                                    <div className="text-2xl font-bold">{contributor.contribution_count}</div>
                                    <div className="text-sm text-muted-foreground">Total Contributions</div>
                                  </div>
                                  <div className="p-4 bg-accent/30 rounded-lg">
                                    <div className="text-2xl font-bold text-primary">
                                      {contributor.contribution_percentage.toFixed(1)}%
                                    </div>
                                    <div className="text-sm text-muted-foreground">IP Ownership</div>
                                  </div>
                                </div>

                                <Separator />

                                {/* Blockchain Proofs */}
                                <div>
                                  <h4 className="font-semibold text-sm mb-3 flex items-center gap-2">
                                    <Shield className="w-4 h-4 text-green-600" />
                                    Blockchain Verifications ({contributor.blockchain_proofs.length})
                                  </h4>
                                  <div className="space-y-2 max-h-60 overflow-y-auto">
                                    {contributor.blockchain_proofs.map((proof, idx) => (
                                      <div key={idx} className="p-3 bg-accent/30 rounded-lg text-xs space-y-1">
                                        <div className="flex items-center gap-2">
                                          <CheckCircle className="w-3 h-3 text-green-600" />
                                          <span className="text-muted-foreground">Verified on:</span>
                                          <span>{formatDate(proof.timestamp)}</span>
                                        </div>
                                        <div className="flex items-start gap-2">
                                          <Hash className="w-3 h-3 mt-0.5 text-muted-foreground" />
                                          <code className="flex-1 break-all text-xs">{proof.tx_hash}</code>
                                        </div>
                                      </div>
                                    ))}
                                  </div>
                                </div>

                                <Separator />

                                {/* Recent Contributions */}
                                <div>
                                  <h4 className="font-semibold text-sm mb-3">
                                    Recent Contributions ({contributor.contributions.length})
                                  </h4>
                                  <div className="space-y-2 max-h-60 overflow-y-auto">
                                    {contributor.contributions.slice(0, 10).map((contrib, idx) => (
                                      <div key={idx} className="p-3 bg-accent/30 rounded-lg text-sm">
                                        <div className="flex items-center justify-between mb-1">
                                          <span className="font-medium">
                                            {contrib.action.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                                          </span>
                                          <span className="text-xs text-muted-foreground">
                                            {formatDate(contrib.timestamp)}
                                          </span>
                                        </div>
                                        {Object.keys(contrib.details).length > 0 && (
                                          <div className="text-xs text-muted-foreground">
                                            {JSON.stringify(contrib.details)}
                                          </div>
                                        )}
                                      </div>
                                    ))}
                                  </div>
                                </div>
                              </div>
                            </DialogContent>
                          </Dialog>
                          
                          <span className="text-xs text-muted-foreground">
                            Joined {new Date(contributor.joined_at).toLocaleDateString()}
                          </span>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            ))}
        </div>

        {/* Export */}
        <div className="pt-4 border-t">
          <Button variant="outline" className="w-full gap-2">
            <Download className="w-4 h-4" />
            Export Contribution Report for IP Application
          </Button>
        </div>
      </CardContent>
    </Card>
  );
};

export default ProjectContributors;
