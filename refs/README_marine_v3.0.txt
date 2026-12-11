
v3.0 release
------------

Website URL: https://www.ebi.ac.uk/metagenomics/genome-catalogues/marine-v3-0

* A total of 215,647 prokaryotic genomes from the marine microbiome were clustered into 24,524 species-level clusters.
* Genomes from 1971 studies were used to generate the catalogue. See the full list of studies in study_list.txt
* The catalogue was generated using MGnify genomes pipeline v4.0.0: https://github.com/EBI-Metagenomics/genomes-catalogue-pipeline/releases/tag/v4.0.0. 
* A protein catalogue was produced with all protein coding sequences clustered at 100%, 95%, 90% and 50% amino acid identity.
* A gene catalogue is the collection of nucleotide sequences corresponding to the protein cluster representatives of the 100% identity clustering. 


## The following files are available for download for the species representative in each species directory within the species_catalogue/ folder:

- genome/
    * [species_accession]_amrfinderplus.tsv.gz : AMR annotations produced by AMRFinderPlus.
    * [species_accession]_annotation_coverage.tsv.gz : A summary of annotation coverage.
    * [species_accession]_antismash.gff.gz : AntiSMASH output file containing biosynthetic gene cluster information.
    * [species_accession]_cazy_summary.tsv.gz : CAZy summary parsed from the eggNOG annotation file.
    * [species_accession]_cog_summary.tsv.gz : COG summary parsed from the eggNOG annotation file.
    * [species_accession]_crisprcasfinder.gff.gz : Unfiltered CRISPRCasFinder results file, including calls that have evidence level 1 and are less likely to be genuine.
    * [species_accession]_crisprcasfinder.tsv.gz : Additional data for CRISPRCasFinder records reported in [species_accession]_crisprcasfinder.gff.
    * [species_accession]_dbcan.gff.gz : dbCAN annotation file containing putative polysaccharide utilisation loci, predicted substrates and functions of member genes.
    * [species_accession]_defense_finder.gff.gz : Anti-phage and anti-defense system annotations.
    * [species_accession]_eggNOG.tsv.gz : eggNOG annotations of the protein coding sequences.
    * [species_accession].faa.gz : Protein sequence FASTA file of the species representative.
    * [species_accession].fna.gz : DNA sequence FASTA file of the genome assembly of the species representative.
    * [species_accession].fna.gz.fai : A samtools-generated index of the genome assembly FASTA file.
    * [species_accession].gff.gz : Genome GFF file with various sequence annotations, including InterPro, eggNOG, Pfam, KEGG, COG, ncRNAs, CRISPR (filtered results with evidence level >= 2), mobilome and viral annotations, biosynthetic gene clusters, antimicrobial resistance genes, putative polysaccharide utilisation loci, anti-phage and anti-defense systems.
    * [species_accession]_InterProScan.tsv.gz : InterProScan annotation of the protein coding sequences.
    * [species_accession]_kegg_classes.tsv.gz : KEGG classes and their counts.
    * [species_accession]_kegg_modules.tsv.gz : KEGG modules and their counts.
    * [species_accession]_kegg_pathways.tsv.gz : KEGG pathway completeness.
    * [species_accession]_mobilome.gff.gz : Annotated viral sequence and mobile elements.
    * [species_accession]_pathofact2_combined_report.tsv.gz : Pathogenicity-related annotations at protein level in TSV format.
    * [species_accession]_rRNAs.fasta.gz : rRNA sequence FASTA file.
    * [species_accession]_sanntis.gff.gz : SanntiS output file containing biosynthetic gene cluster information.


## For species where there is more than one conspecific genome, pan-genomes can be found in:

- pan-genome/
    * pan-genome.fna.gz : Nucleotide sequence FASTA file of the pan-genome.
    * gene_presence_absence.csv.gz : A list of genes in the pan-genome with their annotation and MGYG accessions.
    * gene_presence_absence.Rtab.gz : Presence/absence binary matrix of the pan-genome across all conspecific genomes.
    * gene_prevalence_corrected.txt.gz : Summary file reporting the observed count of each gene in the pan-genome, along with core/middle/rare classifications based on completeness-adjusted frequency. Cut-offs of 95% (core) and 5% (rare) are provided to CELEBRIMBOR prior to adjustment. Note: these classifications may be unreliable for small genome clusters due to limited sample size.
    * mashtree.nwk.gz : Tree generated from the pairwise Mash distances of conspecific genomes.

## Additional files available in the parent directory:

- all_genomes.msh : A Mash sketch of all 215,647 genomes.

- all_genomes/ : Combined GFF/FASTA file (Prokka output) for each of the 215,647 genomes. For species representative genomes, the GFF contains additional annotations as described above.  

- gene_catalogue/: 
    * gene_catalogue-100.ffn.gz : Nucleotide sequences corresponding to the protein cluster representatives in the protein catalogue clustered at 100% amino acid identity.
    * clusters.tsv.gz : A list of gene accession pairs where the first accession is that of a gene included in the gene catalogue as the representative and the second is a gene that is not included in the gene catalogue but belongs in the same cluster based on amino acid identity.

- genomes-all_metadata.tsv : Assembly statistics and metadata of all 215,647 genomes. 

- kraken2_db_marine_v3.0/ : A folder containing the Kraken 2 and Bracken databases. 

- phylogenies/: 
    Note: Alignments and the trees generated from them are based on GTDB-Tk results. Genomes classified only to the domain level by GTDB-Tk (e.g. d__Bacteria;p__;c__;o__;f__;g__;s__) will not be included.
    * bac120_fasttree.nwk : A phylogenetic tree for bacterial genomes in Newick format.
    * bac120_alignment.faa.gz : A multiple sequence alignment for bacterial genomes.
    * ar53_fasttree.nwk : A phylogenetic tree for archaeal genomes in Newick format.
    * ar53_alignment.faa.gz : A multiple sequence alignment for archaeal genomes.
    * iTOL/ : Files for visualising phylogenetic trees in iTOL (https://itol.embl.de). Use bacterial annotation files with the corresponding bacterial tree (bac120_fasttree.nwk) and archaeal annotation files with the corresponding archaeal tree (ar53_fasttree.nwk).
        * cluster_size_arc.txt : A bar chart layer showing the number of genomes in each archaeal species cluster.
        * cluster_size_bac.txt : A bar chart layer showing the number of genomes in each bacterial species cluster.
        * cluster_size_log10_arc.txt : A bar chart layer showing log10(number of genomes + 1) in each archaeal species cluster.
        * cluster_size_log10_bac.txt : A bar chart layer showing log10(number of genomes + 1) in each bacterial species cluster.
        * itol_gtdb-layer_arc_phylum.txt : A colour-coded annotation layer showing the phylum-level taxonomy of archaeal genomes in the phylogenetic tree.
        * itol_gtdb-layer_bac_phylum.txt : A colour-coded annotation layer showing the phylum-level taxonomy of bacterial genomes in the phylogenetic tree.
        * itol_gtdb-legend_arc_phylum.txt : Range colouring of the archaeal tree by phylum, using the same randomly assigned colours as the annotation layer.
        * itol_gtdb-legend_bac_phylum.txt : Range colouring of the bacterial tree by phylum, using the same randomly assigned colours as the annotation layer.
        * novel_existing_arc_phylum-layer.txt : A colour layer distinguishing archaeal genomes assigned to novel species (according to the GTDB release used) from those belonging to existing species. Novel species are shown in light green, existing species in light blue.
        * novel_existing_arc_phylum-legend.txt : Range colouring of the archaeal tree by novel/existing species status, using the same colours as the novelty layer.
        * novel_existing_bac_phylum-layer.txt : A colour layer distinguishing bacterial genomes assigned to novel species (according to the GTDB release used) from those belonging to existing species. Novel species are shown in light green, existing species in light blue.
        * novel_existing_bac_phylum-legend.txt : Range colouring of the bacterial tree by novel/existing species status, using the same colours as the novelty layer.

- protein_catalogue/
    * protein_catalogue-XX.tar.gz
        - protein_catalogue-XX.faa : Protein FASTA file of the clustered, representative sequences. Computed from all genomes in the catalogue (representative and non-representative).
        - protein_catalogue-XX.tsv : Cluster membership of all the protein sequences.
    For 90% identity catalogue only:
        - protein_catalogue-90_eggNOG.tsv : eggNOG annotation results of the protein catalogue.
        - protein_catalogue-90_InterProScan.tsv : InterProScan annotation results of the protein catalogue.
    * proteins.faa.gz : Protein FASTA containing all protein sequences from all genomes in the catalogue (representative and non-representative).
    

## Changes in release v3.0 since v2.0

* 164813 MAGs were added to the catalogue. See the full list and the source projects in added_genomes.tsv
This resulted in 11313 new species and 153333 new strains.
* 32 genomes were removed from the catalogue. See the full list and the reason for each removal in removed_genomes.tsv
    - Genome is not from the marine water biome: 5
    - Genome is eukaryotic: 4
    - Unknown taxonomic domain: 3
    - Removed during curation of redundant genomes derived from the same source sample: 19
    - GUNC failed: 1
* 12 species are no longer in the catalogue. See their previous species representatives in removed_species.tsv
* 2261 species representatives were replaced. See the previous and new representatives and the reason for each replacement in replaced_species_reps.tsv
    - Replaced with a higher quality genome: 2253
    - Previous species representative genome has been removed from the catalogue: 8
* Due to version changes and updates to the pipeline, all annotations were regenerated.
